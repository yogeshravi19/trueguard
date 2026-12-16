# ==============================================================================
# Figure 6: Risk-Coverage Curves on 250 Held-Out TriviaQA Test Questions
#           (TRUEGUARD vs. External Label-Free Baselines)
# Data: E:/trueguard/ieee/overleaf/ieee_figures_R/data/fig6_external_risk_coverage.csv
# Style: Clean, simple IEEE Access publication graphic (600-DPI PNG + Vector PDF)
# ==============================================================================
suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
})

data_path <- "E:/trueguard/ieee/overleaf/ieee_figures_R/data/fig6_external_risk_coverage.csv"
out_dir   <- "E:/trueguard/ieee/overleaf/ieee_figures_R/figures"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

df <- read.csv(data_path, stringsAsFactors = FALSE)

# Build clean legend labels including exact AURC
legend_map <- df %>%
  distinct(method_key, method_label, aurc) %>%
  mutate(legend_label = sprintf("%s (AURC=%.3f)", method_label, aurc))

key_order <- c("tg_4sensor", "tg_isp", "selfcheck_nli", "se_ln", "entropy", "nll")
legend_map <- legend_map %>%
  mutate(method_key = factor(method_key, levels = key_order)) %>%
  arrange(method_key)

df <- df %>%
  left_join(legend_map %>% select(method_key, legend_label), by = "method_key") %>%
  mutate(legend_label = factor(legend_label, levels = legend_map$legend_label))

lbls <- legend_map$legend_label
pal       <- setNames(c("#1F77B4", "#56B4E9", "#D62728", "#2CA02C", "#9467BD", "#7F7F7F"), lbls)
shapes    <- setNames(c(16, 15, 18, 17, 6, 4), lbls)
linetypes <- setNames(c("solid", "dashed", "solid", "dotdash", "dotted", "dotted"), lbls)

p <- ggplot(df, aes(x = coverage_pct, y = selective_accuracy_pct,
                    color = legend_label, shape = legend_label, linetype = legend_label)) +
  geom_line(linewidth = 0.85) +
  geom_point(size = 2.1) +
  scale_x_reverse(breaks = c(100, 90, 80, 70, 60, 50, 46), limits = c(102, 44)) +
  scale_y_continuous(breaks = seq(30, 60, by = 5), limits = c(29, 61)) +
  scale_color_manual(values = pal, name = NULL) +
  scale_shape_manual(values = shapes, name = NULL) +
  scale_linetype_manual(values = linetypes, name = NULL) +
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

ggsave(file.path(out_dir, "Fig6_External_Baselines_RiskCoverage_R.pdf"), p, width = 4.85, height = 3.65, units = "in")
ggsave(file.path(out_dir, "Fig6_External_Baselines_RiskCoverage_R.png"), p, width = 4.85, height = 3.65, units = "in", dpi = 600)
cat("Saved Figure 6 (PDF & 600-DPI PNG) to", out_dir, "\n")
