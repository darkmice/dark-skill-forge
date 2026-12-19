/**
 * Attribution: Liquid Glass UI (https://github.com/bilalgursen/liquid-glass, MIT License)
 * Distortion Waves (Jakub Antalik, MIT) & glimm (Noman Ijaz, MIT).
 *
 * Verbatim presets from `src/site/theme.ts` and `docs/action-button`:
 * - `THEME_TURN` + `THEME_PALETTE`: Official site bidirectional theme curtain
 *   (sunset orange->red->purple->indigo into Dark; dawn teal->cyan->blue->indigo into Light).
 * - `LIQUID_SWEEP_BLUE`: Official 4-stop liquid blue ramp for opt-in `<GlassActionButton>`.
 */

/** Official 4-stop vivid liquid blue wave ramp [deep, vivid, light, pale] for GlassActionButton */
export const LIQUID_SWEEP_BLUE = ['#0b3fb8', '#0a6cff', '#5aa9ff', '#d6e9ff'] as const

/** Verbatim official `src/site/theme.ts` TURN parameters (glimm soft-dissolve curtain) */
export const THEME_TURN = {
  look: 'band' as const,
  gather: 620,
  hold: 1,
  strike: 1,
  snap: 440,
  release: 220,
  run: 2700,
  tight: 28,
  curve: 0.12,
  alpha: 1.1,
  brightness: 1.15,
  dim: 1.15,
  swell: 0.15,
  tones: 0,
  soft: 1.2,
  dusk: 0.09,
} as const

/** Verbatim official `src/site/theme.ts` directional OKLCH-fitted cosine palettes */
export const THEME_PALETTE = {
  dark: {
    a: [0.6845, 0.4668, 0.5485] as [number, number, number],
    b: [0.3523, 0.3275, 0.4449] as [number, number, number],
    c: [0.5, 0.5, 0.5] as [number, number, number],
    d: [0.8777, 0.2144, 0.525] as [number, number, number],
  },
  light: {
    a: [0.2145, 0.5587, 0.8347] as [number, number, number],
    b: [0.258, 0.2285, 0.173] as [number, number, number],
    c: [0.5, 0.5, 0.5] as [number, number, number],
    d: [0.3511, 0.9302, 0.6401] as [number, number, number],
  },
} as const
