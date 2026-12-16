# ==============================================================================
# Figure 7: Matched-Coverage Selective Prediction on TriviaQA (n = 250 Test)
#           Comparing TRUEGUARD Ablations, Baselines, and 3-Tier Controller
# Data: E:/trueguard/ieee/overleaf/ieee_figures_R/data/fig7_matched_coverage.csv
#       E:/trueguard/ieee/overleaf/ieee_figures_R/data/fig7_controller_point.csv
# Style: Clean, simple IEEE Access publication graphic (600-DPI PNG + Vector PDF)
# ==============================================================================
suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
})

data_dir <- "E:/trueguard/ieee/overleaf/ieee_figures_R/data"
out_dir  <- "E:/trueguard/ieee/overleaf/ieee_figures_R/figures"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

df   <- read.csv(file.path(data_dir, "fig7_matched_coverage.csv"), stringsAsFactors = FALSE)
ctrl <- read.csv(file.path(data_dir, "fig7_controller_point.csv"), stringsAsFactors = FALSE)

legend_map <- df %>%
  distinct(method_key, method_label, aurc) %>%
  mutate(legend_label = sprintf("%s (AURC=%.3f)", method_label, aurc))

key_order <- c("TRUEGUARD_4sensor", "ISP_only", "Scalars_only", "Entropy_baseline", "NLL_baseline")
legend_map <- legend_map %>%
  mutate(method_key = factor(method_key, levels = key_order)) %>%
  arrange(method_key)

df <- df %>%
  left_join(legend_map %>% select(method_key, legend_label), by = "method_key") %>%
  mutate(legend_label = factor(legend_label, levels = legend_map$legend_label))

ctrl_lbl <- sprintf("3-Tier Controller (%.2f%% @ %.0f%%)", ctrl$selective_accuracy_pct[1], ctrl$coverage_pct[1])
ctrl$legend_label <- factor(ctrl_lbl, levels = c(legend_map$legend_label, ctrl_lbl))
df$legend_label   <- factor(as.character(df$legend_label), levels = c(legend_map$legend_label, ctrl_lbl))

all_lbls  <- c(legend_map$legend_label, ctrl_lbl)
pal       <- setNames(c("#1F77B4", "#56B4E9", "#2CA02C", "#9467BD", "#7F7F7F", "#D62728"), all_lbls)
shapes    <- setNames(c(16, 15, 17, 6, 4, 8), all_lbls)
linetypes <- setNames(c("solid", "dashed", "dotdash", "dotted", "dotted", "blank"), all_lbls)

p <- ggplot(df, aes(x = coverage_pct, y = selective_accuracy_pct,
                    color = legend_label, shape = legend_label, linetype = legend_label)) +
  geom_line(linewidth = 0.85) +
  geom_point(size = 2.1) +
  geom_point(
    data = ctrl,
    aes(x = coverage_pct, y = selective_accuracy_pct, color = legend_label, shape = legend_label),
    size = 3.2, stroke = 1.0, inherit.aes = FALSE
  ) +
  scale_x_reverse(breaks = c(100, 90, 80, 70, 60, 50, 46), limits = c(102, 44)) +
  scale_y_continuous(breaks = seq(30, 60, by = 5), limits = c(29, 61)) +
  scale_color_manual(values = pal, name = NULL, drop = FALSE) +
  scale_shape_manual(values = shapes, name = NULL, drop = FALSE) +
  scale_linetype_manual(values = linetypes, name = NULL, drop = FALSE) +
  labs(
    x = "Answer Coverage (%)",
    y = "Selective Accuracy Among Answered (%)"
  ) +
  theme_bw(base_size = 9) +
  theme(
    panel.grid.major      = element_line(color = "#EAEAEA", linewidth = 0.4),
    panel.grid.minor      = element_blank(),
    panel.border          = element_rect(color = "#333333", linewidth = 0.6),
    axis.text             = element_text(color = "#222222", size = 8.2),
    axis.title            = element_text(color = "#111111", size = 8.8),
    legend.position       = "bottom",
    legend.box            = "horizontal",
    legend.text           = element_text(size = 6.7),
    legend.key.height     = unit(0.8, "lines"),
    legend.key.width      = unit(1.2, "lines"),
    legend.spacing.x      = unit(0.15, "cm"),
    legend.margin         = margin(t = 0, b = 0),
    plot.margin           = margin(5, 8, 4, 5)
  ) +
  guides(color = guide_legend(ncol = 2, byrow = TRUE))

ggsave(file.path(out_dir, "Fig7_Matched_Coverage_TriviaQA_R.pdf"), p, width = 4.95, height = 3.65, units = "in")
ggsave(file.path(out_dir, "Fig7_Matched_Coverage_TriviaQA_R.png"), p, width = 4.95, height = 3.65, units = "in", dpi = 600)
cat("Saved Figure 7 (PDF & 600-DPI PNG) to", out_dir, "\n")
