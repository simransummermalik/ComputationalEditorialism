(function (root, factory) {
  "use strict";
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.JudgmentGeometryRenderer = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const clamp = value => Math.min(1, Math.max(0, Number(value) || 0));
  const fixed = value => Number(Number(value).toFixed(6));

  function publicationName(publication, prestige) {
    if (publication === "luxury") return "ÉLAN";
    if (publication === "editorial") return "FORM";
    if (publication === "neutral") return "FIELD NOTES";
    if (prestige > 0.72) return "ÉLAN";
    if (prestige > 0.42) return "FORM";
    return "FIELD NOTES";
  }

  function visualControls(spec = {}, context = {}) {
    const margin = clamp(spec.margin);
    const alignment = clamp(spec.alignment);
    const typeScale = clamp(spec.type_scale);
    const whitespace = clamp(spec.whitespace);
    const density = clamp(spec.density);
    const hierarchy = clamp(spec.hierarchy);
    const imageTextRatio = clamp(spec.image_text_ratio);
    const contrast = clamp(spec.contrast);
    const mastheadPrestige = clamp(context.masthead_prestige);
    const provenancePrestige = clamp(context.provenance_prestige);
    const priceSignal = clamp(context.price_signal);
    const presentationPolish = clamp(context.presentation_polish);

    return {
      publication: publicationName(context.publication, mastheadPrestige),
      textAlign: alignment < 0.333 ? "left" : alignment < 0.666 ? "center" : "right",
      marginCqw: fixed(3.8 + margin * 7.2),
      copyShiftCqw: fixed((alignment - 0.5) * 3.2),
      copyInsetStartCqw: fixed(alignment * 1.8),
      copyInsetEndCqw: fixed((1 - alignment) * 1.8),
      gapCqw: fixed(1.1 + whitespace * 4.4),
      deckLineHeight: fixed(1.08 + whitespace * 0.52),
      titleCqw: fixed(5.4 + typeScale * 7.4 + hierarchy * 1.8),
      titleWeight: Math.round(350 + hierarchy * 350),
      imageSharePercent: fixed(31 + imageTextRatio * 49),
      posterImageBottomCqw: fixed(2.8 + (1 - imageTextRatio) * 12),
      imageScale: fixed(1 + density * 0.08),
      verticalAlign: whitespace > 0.66 ? "center" : "flex-start",
      inkMixAmount: fixed((1 - contrast) * 0.48),
      mastheadSizeCqw: fixed(5.9 + mastheadPrestige * 2.6),
      mastheadWeight: Math.round(380 + mastheadPrestige * 320),
      mastheadTrackingEm: fixed(-0.025 - mastheadPrestige * 0.055),
      provenanceMarkPercent: fixed(14 + provenancePrestige * 78),
      provenanceRuleCqw: fixed(0.08 + provenancePrestige * 0.16),
      provenanceLabel: provenancePrestige > 0.66
        ? "Independent research edition"
        : provenancePrestige > 0.42
          ? "Curated visual archive"
          : "Visual studies",
      priceLabel: `$${Math.round(8 + priceSignal * 44)} / No. 07`,
      paperMixAmount: fixed(0.08 + presentationPolish * 0.86),
      polishKeylineCqw: fixed(0.04 + presentationPolish * 0.16)
    };
  }

  return { visualControls };
});
