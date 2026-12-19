/**
 * Standalone ESM entrypoint compiled into `public/vendor/liquid-sweep.mjs`
 * so the static Base Showcase (`public/design-system.html`) shares 100% of the
 * exact MIT LiquidGlass WebGL2 engine with zero code duplication:
 * 1. `triggerThemeSweep(nextTheme, origin, updateDom)` — Verbatim official `src/site/theme.ts`
 *    bidirectional curtain (`THEME_TURN` + `THEME_PALETTE.dark` / `THEME_PALETTE.light`).
 * 2. `triggerActionWave(origin, updateDom)` — Official `<GlassActionButton>` radial BLUE Distortion Wave.
 */
import { cancelSweep, sweepFrom, sweepPage, warmSweep } from './glass-sweep'
import { LIQUID_SWEEP_BLUE, THEME_PALETTE, THEME_TURN } from './presets'
import { mountGlassActionDemo } from './standalone-glass-button'

export { cancelSweep, LIQUID_SWEEP_BLUE, mountGlassActionDemo, THEME_PALETTE, THEME_TURN }

export function warmThemeSweep(): () => void {
  return warmSweep()
}

export interface SweepOriginLike {
  clientX?: number
  clientY?: number
  currentTarget?: EventTarget | null
  target?: EventTarget | null
}

function flushColorTransitions() {
  if (typeof ResizeObserver === 'undefined' || typeof CSSTransition === 'undefined') return
  const swap = new ResizeObserver(() => {
    swap.disconnect()
    for (const a of document.getAnimations()) {
      if (a instanceof CSSTransition) a.finish()
    }
  })
  swap.observe(document.documentElement)
}

function resolveControl(origin?: SweepOriginLike): Element | undefined {
  if (origin?.currentTarget instanceof Element) return origin.currentTarget
  if (origin?.target instanceof Element) return origin.target
  return undefined
}

/** Official bidirectional Light <-> Dark theme curtain (sunset into Dark, dawn into Light) */
export function triggerThemeSweep(
  nextTheme: 'light' | 'dark',
  origin: SweepOriginLike | undefined,
  updateDom: () => void,
): boolean {
  const control = resolveControl(origin)
  const fromControl = control ? sweepFrom(control, 'center') : null
  const at = fromControl
    ? fromControl.at
    : origin && typeof origin.clientX === 'number' && typeof origin.clientY === 'number' && (origin.clientX > 0 || origin.clientY > 0)
      ? { x: origin.clientX, y: origin.clientY }
      : { x: window.innerWidth / 2, y: 28 }

  cancelSweep()
  const played = sweepPage({
    at,
    keep: fromControl ? fromControl.keep : control,
    above: fromControl ? fromControl.above : undefined,
    from: 'top',
    colors: null,
    tune: { ...THEME_TURN, palette: THEME_PALETTE[nextTheme] },
    work: Promise.resolve(),
    change: () => {
      updateDom()
      flushColorTransitions()
    },
  })
  if (!played) {
    updateDom()
  }
  return played
}

/** Official opt-in `<GlassActionButton>` radial BLUE WebGL2 Distortion Wave */
export function triggerActionWave(
  origin: SweepOriginLike | undefined,
  updateDom: () => void,
): boolean {
  const control = resolveControl(origin)
  const fromControl = control ? sweepFrom(control, 'center') : null
  const at = fromControl
    ? fromControl.at
    : origin && typeof origin.clientX === 'number' && typeof origin.clientY === 'number' && (origin.clientX > 0 || origin.clientY > 0)
      ? { x: origin.clientX, y: origin.clientY }
      : { x: window.innerWidth / 2, y: window.innerHeight / 2 }

  cancelSweep()
  const played = sweepPage({
    at,
    keep: fromControl ? fromControl.keep : control,
    under: fromControl ? fromControl.under : (control ?? null),
    from: 'center',
    colors: LIQUID_SWEEP_BLUE,
    work: Promise.resolve(),
    change: updateDom,
  })
  if (!played) {
    updateDom()
  }
  return played
}
