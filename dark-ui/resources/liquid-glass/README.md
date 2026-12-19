# LiquidGlass WebGL2 Engine Reference Assets (MIT)

Verbatim zero-dependency WebGL2 optical glass & transition engine vendored into `base-to-soul-ui` for direct copy-in across products — **never hand-write a simplified CSS or toy WebGL ring when this production engine is available**.

- **Upstream License & Attribution**: MIT License
  - Liquid Glass UI (`https://github.com/bilalgursen/liquid-glass`)
  - Distortion Waves (`Jakub Antalik`, MIT)
  - glimm (`Noman Ijaz`, MIT)
- **External Dependencies**: `0` (works natively with React 19 + Tailwind v4 + Vite / TanStack Start).
- **Local Enhancement Included**: `cancelSweep()` exported from `glass-sweep.ts` so rapid bidirectional Light ↔ Dark clicks cleanly preempt any trailing curtain/particles instead of silently falling back to an un-animated snap.

---

## Files Included

| File | Role |
|---|---|
| `engine.ts` | Shared WebGL2/WebGL RAF scheduler, SDF glass host registry & `surfaceColorOf()` |
| `dom-snapshot.ts` | Offscreen DOM-to-canvas snapshotter for real-time lens refraction |
| `glass-gather.ts` | Elastic page lean-in & ripple anticipation around pressed control |
| `glass-wave-model.ts` | Distortion Waves timeline, spring front, rim lumps & 89-particle kinematics |
| `glass-wave-renderer.ts` | WebGL2 multi-pass separable Gaussian blur + chromatic aberration lens + OKLab wave band |
| `glass-sweep.ts` | Unified `sweepPage` / `sweepFrom` / `warmSweep` / `cancelSweep` orchestrator (`band` + `wave`) |
| `glass-layer.tsx` | React WebGL2 glass surface wrapper |
| `glass-action-button.tsx` | Opt-in Base `<GlassActionButton>` (SDF droplet fusion + Fresnel highlight + `sweep`) |
| `presets.ts` | Verbatim official `THEME_TURN`, `THEME_PALETTE.dark` / `THEME_PALETTE.light`, `LIQUID_SWEEP_BLUE` |
| `standalone-glass-button.tsx` | Self-contained React 19 mount helper rendering genuine `<GlassActionButton>` in static HTML prototypes (zero Tailwind required on host) |
| `theme-sweep-standalone.ts` | Standalone ESM entry (`triggerThemeSweep`, `triggerActionWave`, `mountGlassActionDemo`, `warmThemeSweep`) for static HTML prototypes |
| `build-liquid-sweep.mjs` | Vite 8 library bundler compiling `theme-sweep-standalone.ts` → `public/vendor/liquid-sweep.mjs` |

---

## Integration Rules (Layer 0 Isolation)

1. **Keep out of `src/components/ui/`**: Copy `.ts`/`.tsx` files from this skill's `resources/liquid-glass/` folder (all internal imports are pure relative `./...`, zero alias assumptions) into `<project>/src/lib/liquid-glass/` so Layer 0 Base stays 100% Token-Only and passes `scripts/audit_base_isolation.mjs` (`G1–G7`).
   ```bash
   mkdir -p src/lib/liquid-glass
   cp <skill-dir>/resources/liquid-glass/*.ts \
      <skill-dir>/resources/liquid-glass/*.tsx \
      src/lib/liquid-glass/
   ```
   > Upstream sync source (if refreshing to a newer release): `https://liquidglass.onemorethink.dev/r/action-button.json` & `https://github.com/bilalgursen/liquid-glass`.
2. **Always lazy-load**: Dynamically `import('./liquid-glass/glass-sweep')` on idle (`600ms`) or click so initial route bundle size is unaffected.
3. **Never add conflicting `::view-transition-old/new(root)` z-index rules in app CSS**: `glass-sweep.ts` injects its own `SWEEP_CSS` (`html[data-sweep]`).

---

## Usage Recipes

### 1. Bidirectional Light ↔ Dark Theme Curtain (`src/lib/theme.tsx`)
```ts
const mod = await import('./liquid-glass/glass-sweep')
mod.cancelSweep()
const from = control ? mod.sweepFrom(control, 'center') : null
const played = mod.sweepPage({
  at: from ? from.at : fallbackAt,
  keep: from ? from.keep : control,
  above: from ? from.above : undefined,
  from: 'top',
  colors: null,
  tune: { ...THEME_TURN, palette: THEME_PALETTE[next] },
  work: Promise.resolve(),
  change: () => flushSync(() => applyThemeDom(next)), // set class="dark", data-theme, color-scheme + ResizeObserver CSSTransition.finish()
})
if (!played) applyThemeDom(next)
```

### 2. Opt-in Base `<GlassActionButton>` (Max 1 Hero CTA per Viewport)
```tsx
import { GlassActionButton } from './lib/liquid-glass/glass-action-button'
import { LIQUID_SWEEP_BLUE } from './lib/liquid-glass/presets'

<GlassActionButton
  size="lg"
  material="tinted"
  aria-label="Deploy to production"
  className="bg-[var(--accent)] text-white"
  pendingLabel="Deploying"
  successLabel="Deployed"
  onAction={handleDeploy}
  sweep={{ from: 'center', colors: LIQUID_SWEEP_BLUE }}
>
  Deploy to production
</GlassActionButton>
```

### 3. Static HTML Base Prototype (`public/design-system.html`)
Copy `build-liquid-sweep.mjs` to `scripts/build-liquid-sweep.mjs`, run `node scripts/build-liquid-sweep.mjs`, then dynamically import `./vendor/liquid-sweep.mjs` inside the HTML prototype (`triggerThemeSweep(next, event, updateDom)` and `triggerActionWave(origin, updateDom)`).
