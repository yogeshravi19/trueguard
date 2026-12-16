# ==============================================================================
# Figure 4: Target-Domain Few-Shot Refitting vs. Simple Baselines (R / ggplot2)
# Data: E:/trueguard/ieee/overleaf/ieee_figures_R/data/fig4_fewshot.csv
# Style: Clean, simple IEEE Access publication graphic (600-DPI PNG + Vector PDF)
# ==============================================================================
suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
})

data_path <- "E:/trueguard/ieee/overleaf/ieee_figures_R/data/fig4_fewshot.csv"
out_dir   <- "E:/trueguard/ieee/overleaf/ieee_figures_R/figures"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

df <- read.csv(data_path, stringsAsFactors = FALSE)

# Clean ordered factor levels
df$dataset_label <- factor(
  df$dataset_label,
  levels = c(
    "FaithDial (Dialogue)",
    "WikiBio-GPT3 (Biography)",
    "FEVER (Claim Verification)",
    "XSum-Factuality (Summarization)"
  ),
  labels = c(
    "FaithDial\n(Dialogue)",
    "WikiBio-GPT3\n(Biography)",
    "FEVER\n(Claim Verification)",
    "XSum-Factuality\n(Summarization)"
  )
)

method_levels <- c(
  "Target-Only TRUEGUARD",
  "Answer TF-IDF (No LLM)",
  "1D EEM Calibrated",
  "1D Length (LEN)",
  "Source Risk Recalibrated"
)
df$method <- factor(df$method, levels = method_levels)

# Unique zero-shot reference line per facet
zs_df <- df %>%
  distinct(dataset_label, zeroshot_auroc)

# Simple, classic, high-contrast academic palette
pal <- c(
  "Target-Only TRUEGUARD"    = "#1F77B4",
  "Answer TF-IDF (No LLM)"   = "#FF7F0E",
  "1D EEM Calibrated"        = "#2CA02C",
  "1D Length (LEN)"          = "#D62728",
  "Source Risk Recalibrated" = "#7F7F7F"
)

shapes <- c(
  "Target-Only TRUEGUARD"    = 16, # solid circle
  "Answer TF-IDF (No LLM)"   = 15, # solid square
  "1D EEM Calibrated"        = 17, # solid triangle
  "1D Length (LEN)"          = 18, # solid diamond
  "Source Risk Recalibrated" = 4   # cross
)

linetypes <- c(
  "Target-Only TRUEGUARD"    = "solid",
  "Answer TF-IDF (No LLM)"   = "dashed",
  "1D EEM Calibrated"        = "dotdash",
  "1D Length (LEN)"          = "dotted",
  "Source Risk Recalibrated" = "solid"
)

p <- ggplot(df, aes(x = K, y = mean_auroc, color = method, shape = method, linetype = method)) +
  geom_hline(yintercept = 0.50, color = "#CCCCCC", linewidth = 0.45) +
  geom_hline(
    data = zs_df,
    aes(yintercept = zeroshot_auroc),
    color = "#333333", linetype = "dotted", linewidth = 0.65,
    inherit.aes = FALSE
  ) +
  geom_errorbar(
    aes(ymin = mean_auroc - sd_auroc, ymax = mean_auroc + sd_auroc),
    width = 10, linewidth = 0.4, alpha = 0.75, show.legend = FALSE
  ) +
  geom_line(linewidth = 0.75) +
  geom_point(size = 2.0) +
  facet_wrap(~ dataset_label, nrow = 1) +
  scale_color_manual(values = pal, name = NULL) +
  scale_shape_manual(values = shapes, name = NULL) +
  scale_linetype_manual(values = linetypes, name = NULL) +
  scale_x_continuous(breaks = c(50, 100, 250), limits = c(32, 268)) +
  scale_y_continuous(breaks = seq(0.45, 0.85, by = 0.10), limits = c(0.42, 0.88)) +
  labs(
    x = "Target Labeled Examples (K)",
    y = "Test AUROC (40% Disjoint Split)",
    caption = "Dotted horizontal line in each panel = exact zero-shot unrefit AUROC; error bars = \u00b11 SD over 10 seeds."
  ) +
  theme_bw(base_size = 9) +
  theme(
    panel.grid.major = element_line(color = "#EAEAEA", linewidth = 0.4),
    panel.grid.minor = element_blank(),
    panel.border     = element_rect(color = "#333333", linewidth = 0.6),
    strip.background = element_rect(fill = "#F5F5F5", color = "#333333", linewidth = 0.6),
    strip.text       = element_text(face = "bold", size = 8.5, color = "#111111"),
    axis.text        = element_text(color = "#222222", size = 8),
    axis.title       = element_text(color = "#111111", size = 8.8),
    legend.position  = "bottom",
    legend.box       = "horizontal",
    legend.text      = element_text(size = 8),
    legend.key.width = unit(1.4, "lines"),
    legend.margin    = margin(t = 0, b = 0),
    plot.caption     = element_text(size = 7.3, color = "#555555", hjust = 0.5, margin = margin(t = 2)),
    plot.margin      = margin(5, 6, 4, 5)
  ) +
  guides(color = guide_legend(nrow = 2, byrow = TRUE))

ggsave(file.path(out_dir, "Fig4_FewShot_Refitting_R.pdf"), p, width = 7.16, height = 2.85, units = "in")
ggsave(file.path(out_dir, "Fig4_FewShot_Refitting_R.png"), p, width = 7.16, height = 2.85, units = "in", dpi = 600)
cat("Saved Figure 4 (PDF & 600-DPI PNG) to", out_dir, "\n")
