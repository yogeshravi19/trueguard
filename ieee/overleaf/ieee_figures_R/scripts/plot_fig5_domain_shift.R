# ==============================================================================
# Figure 5: Domain-Shift Diagnostics (a) ISP Cosine Alignment, (b) EEM AUROC
# Data: E:/trueguard/ieee/overleaf/ieee_figures_R/data/fig5a_cosine.csv & fig5b_eem.csv
# Style: Clean, simple IEEE Access publication graphic (600-DPI PNG + Vector PDF)
# ==============================================================================
suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
  library(tidyr)
  library(patchwork)
})

data_dir <- "E:/trueguard/ieee/overleaf/ieee_figures_R/data"
out_dir  <- "E:/trueguard/ieee/overleaf/ieee_figures_R/figures"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

# --- Panel (a): Within-Domain Split-Half vs. Cross-Domain Cosine ---
df_a <- read.csv(file.path(data_dir, "fig5a_cosine.csv"), stringsAsFactors = FALSE)
rand_sd <- df_a$random_2048d_sd[1]

df_a <- df_a %>%
  arrange(within_mean) %>%
  mutate(dataset_label = factor(dataset_label, levels = dataset_label))

df_a_cross <- df_a %>% filter(!is.na(cross_mean))

p_a <- ggplot(df_a, aes(y = dataset_label)) +
  annotate(
    "rect",
    xmin = -rand_sd, xmax = rand_sd, ymin = -Inf, ymax = Inf,
    fill = "#E0E0E0", alpha = 0.85
  ) +
  geom_vline(xintercept = 0, color = "#444444", linetype = "dashed", linewidth = 0.5) +
  geom_col(
    aes(x = within_mean, fill = "Within-Domain Split-Half"),
    width = 0.62, color = "#134B73", linewidth = 0.3
  ) +
  geom_errorbar(
    aes(xmin = within_mean - within_sd, xmax = within_mean + within_sd),
    orientation = "y", width = 0.22, color = "#111111", linewidth = 0.45
  ) +
  geom_point(
    data = df_a_cross,
    aes(x = cross_mean, color = "Cross-Domain (vs. Source)"),
    shape = 18, size = 3.0
  ) +
  scale_fill_manual(values = c("Within-Domain Split-Half" = "#1F77B4"), name = NULL) +
  scale_color_manual(values = c("Cross-Domain (vs. Source)" = "#D62728"), name = NULL) +
  scale_x_continuous(limits = c(-0.08, 0.75), breaks = seq(0, 0.7, by = 0.1)) +
  labs(
    title = "(a) ISP Probe Weight Cosine Similarity",
    x = "4-Layer Mean Cosine Similarity",
    y = NULL
  ) +
  theme_bw(base_size = 8.8) +
  theme(
    panel.grid.major.x = element_line(color = "#EAEAEA", linewidth = 0.4),
    panel.grid.major.y = element_blank(),
    panel.grid.minor   = element_blank(),
    panel.border       = element_rect(color = "#333333", linewidth = 0.6),
    plot.title         = element_text(face = "bold", size = 8.8, hjust = 0.5, color = "#111111"),
    axis.text          = element_text(color = "#222222", size = 7.8),
    axis.title         = element_text(color = "#111111", size = 8.3),
    legend.position    = "bottom",
    legend.box         = "vertical",
    legend.spacing.y   = unit(0.05, "cm"),
    legend.margin      = margin(t = 0, b = 0),
    legend.text        = element_text(size = 7.3),
    legend.key.size    = unit(0.75, "lines")
  )

# --- Panel (b): Raw vs. Length-Controlled EEM AUROC ---
df_b <- read.csv(file.path(data_dir, "fig5b_eem.csv"), stringsAsFactors = FALSE) %>%
  arrange(raw_eem_auroc) %>%
  mutate(dataset_label = factor(dataset_label, levels = dataset_label))

df_b_long <- df_b %>%
  select(dataset_label, raw_eem_auroc, within_quartile_eem_auroc) %>%
  pivot_longer(
    cols = c(raw_eem_auroc, within_quartile_eem_auroc),
    names_to = "metric",
    values_to = "auroc"
  ) %>%
  mutate(metric = factor(
    metric,
    levels = c("within_quartile_eem_auroc", "raw_eem_auroc"),
    labels = c("Within-Length-Quartile EEM", "Raw EEM AUROC")
  ))

df_b_lm <- df_b %>% filter(!is.na(length_matched_eem_auroc))

p_b <- ggplot(df_b_long, aes(y = dataset_label, x = auroc, fill = metric)) +
  geom_vline(xintercept = 0.50, color = "#444444", linetype = "dashed", linewidth = 0.5) +
  geom_col(
    position = position_dodge(width = 0.68),
    width = 0.62, color = "#333333", linewidth = 0.25
  ) +
  geom_point(
    data = df_b_lm,
    aes(x = length_matched_eem_auroc, y = dataset_label, color = "Length-Matched (|\u0394L| \u2264 2)"),
    inherit.aes = FALSE,
    shape = 16, size = 2.0
  ) +
  scale_fill_manual(
    values = c(
      "Raw EEM AUROC"              = "#FF7F0E",
      "Within-Length-Quartile EEM" = "#2CA02C"
    ),
    name = NULL,
    breaks = c("Raw EEM AUROC", "Within-Length-Quartile EEM")
  ) +
  scale_color_manual(
    values = c("Length-Matched (|\u0394L| \u2264 2)" = "#111111"),
    name = NULL
  ) +
  coord_cartesian(xlim = c(0.18, 0.92)) +
  scale_x_continuous(breaks = seq(0.2, 0.9, by = 0.1)) +
  labs(
    title = "(b) Raw vs. Length-Controlled EEM AUROC",
    x = "EEM AUROC (0.50 = Chance)",
    y = NULL
  ) +
  theme_bw(base_size = 8.8) +
  theme(
    panel.grid.major.x = element_line(color = "#EAEAEA", linewidth = 0.4),
    panel.grid.major.y = element_blank(),
    panel.grid.minor   = element_blank(),
    panel.border       = element_rect(color = "#333333", linewidth = 0.6),
    plot.title         = element_text(face = "bold", size = 8.8, hjust = 0.5, color = "#111111"),
    axis.text          = element_text(color = "#222222", size = 7.8),
    axis.title         = element_text(color = "#111111", size = 8.3),
    legend.position    = "bottom",
    legend.box         = "vertical",
    legend.spacing.y   = unit(0.05, "cm"),
    legend.margin      = margin(t = 0, b = 0),
    legend.text        = element_text(size = 7.3),
    legend.key.size    = unit(0.75, "lines")
  )

combined <- (p_a | p_b) +
  plot_annotation(
    caption = "Gray band in (a) = theoretical random 2048-d cosine noise (\u00b11 SD = \u00b10.0221).",
    theme = theme(
      plot.caption = element_text(size = 7.3, color = "#555555", hjust = 0.5, margin = margin(t = 2))
    )
  )

ggsave(file.path(out_dir, "Fig5_Domain_Shift_Diagnostics_R.pdf"), combined, width = 7.16, height = 3.25, units = "in", device = cairo_pdf)
ggsave(file.path(out_dir, "Fig5_Domain_Shift_Diagnostics_R.png"), combined, width = 7.16, height = 3.25, units = "in", dpi = 600)
cat("Saved Figure 5 (PDF & 600-DPI PNG) to", out_dir, "\n")
