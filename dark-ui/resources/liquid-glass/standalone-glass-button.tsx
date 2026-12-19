/**
 * Standalone mount helper for rendering the genuine MIT WebGL2 `<GlassActionButton>`
 * inside static HTML prototypes (e.g. `public/design-system.html`) without requiring
 * Tailwind CSS on the host page.
 */
import * as React from 'react'
import { createRoot, type Root } from 'react-dom/client'
import { GlassActionButton } from './glass-action-button'
import { LIQUID_SWEEP_BLUE } from './presets'

const STANDALONE_STYLE_ID = 'liquid-glass-standalone-utilities'

const STANDALONE_CSS = `
[data-glass-standalone] {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
[data-glass-standalone] [data-glass-host] {
  position: relative;
  display: inline-flex;
  flex-shrink: 0;
  align-items: center;
  height: 48px;
  padding-left: 24px;
  border: 0;
  border-radius: 9999px;
  background-color: var(--accent, #0a6cff);
  color: oklch(from var(--accent, #0a6cff) clamp(0.165, (0.64 - l) * 999, 0.985) 0.008 h);
  font-family: inherit;
  font-size: 15px;
  font-weight: 600;
  line-height: 1;
  white-space: nowrap;
  cursor: pointer;
  outline: none;
  user-select: none;
  -webkit-user-select: none;
}
[data-glass-standalone] [data-glass-host]:focus-visible {
  box-shadow: 0 0 0 2px var(--ring-border, #3291ff), 0 0 0 5px var(--ring-halo, rgba(50,145,255,0.28));
}
[data-glass-standalone] [data-glass-host][aria-disabled="true"] {
  cursor: default;
}
[data-glass-standalone] .relative { position: relative; }
[data-glass-standalone] .absolute { position: absolute; }
[data-glass-standalone] .top-0 { top: 0; }
[data-glass-standalone] .right-0 { right: 0; }
[data-glass-standalone] .inset-y-2 { top: 8px; bottom: 8px; }
[data-glass-standalone] .w-px { width: 1px; }
[data-glass-standalone] .bg-current { background-color: currentColor; }
[data-glass-standalone] .opacity-20 { opacity: 0.2; }
[data-glass-standalone] .flex { display: flex; }
[data-glass-standalone] .inline-flex { display: inline-flex; }
[data-glass-standalone] .items-center { align-items: center; }
[data-glass-standalone] .justify-center { justify-content: center; }
[data-glass-standalone] .shrink-0 { flex-shrink: 0; }
[data-glass-standalone] .box-content { box-sizing: content-box; }
[data-glass-standalone] .overflow-hidden { overflow: hidden; }
[data-glass-standalone] .invisible { visibility: hidden; }
[data-glass-standalone] .pointer-events-none { pointer-events: none; }
[data-glass-standalone] .-m-4 { margin: -16px; }
[data-glass-standalone] .p-4 { padding: 16px; }
[data-glass-standalone] .size-12 { width: 48px; height: 48px; }
[data-glass-standalone] .size-12 svg { width: 18px; height: 18px; flex-shrink: 0; }
[data-glass-standalone] .duration-300 {
  transition-duration: 300ms;
  transition-timing-function: cubic-bezier(0.2, 0.8, 0.2, 1);
}
[data-glass-standalone] .transition-\\[width\\] { transition-property: width; }
[data-glass-standalone] .transition-\\[translate\\] { transition-property: translate; }
[data-glass-standalone] .sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border-width: 0;
}
@media (prefers-reduced-motion: reduce) {
  [data-glass-standalone] .duration-300 { transition: none; }
}
`

function ensureStandaloneStyle() {
  if (typeof document === 'undefined') return
  if (document.getElementById(STANDALONE_STYLE_ID)) return
  const style = document.createElement('style')
  style.id = STANDALONE_STYLE_ID
  style.textContent = STANDALONE_CSS
  document.head.appendChild(style)
}

const wait = (ms: number) => new Promise((resolve) => window.setTimeout(resolve, ms))

interface DemoProps {
  onSweep?: (count: number) => void
}

function StandaloneGlassActionDemo({ onSweep }: DemoProps) {
  const [run, setRun] = React.useState(0)
  const [count, setCount] = React.useState(0)

  return (
    <div data-glass-standalone="">
      <GlassActionButton
        resetKey={run}
        size="lg"
        material="tinted"
        aria-label="Deploy to production"
        pendingLabel="Deploying"
        successLabel="Deployed"
        onAction={() => wait(1150)}
        sweep={{
          from: 'center',
          colors: LIQUID_SWEEP_BLUE,
          change: () => {
            setCount((prev) => {
              const next = prev + 1
              onSweep?.(next)
              return next
            })
          },
        }}
      >
        Deploy to production
      </GlassActionButton>
      <button
        type="button"
        className="base-btn base-btn-ghost base-btn-xs"
        onClick={() => setRun((r) => r + 1)}
      >
        重播
      </button>
      {count > 0 && (
        <span className="mono subtle" style={{ fontSize: '11px' }}>
          sweep ×{count}
        </span>
      )}
    </div>
  )
}

const roots = new WeakMap<HTMLElement, Root>()

export function mountGlassActionDemo(
  container: HTMLElement,
  options?: { onSweep?: (count: number) => void },
): () => void {
  ensureStandaloneStyle()
  let root = roots.get(container)
  if (!root) {
    root = createRoot(container)
    roots.set(container, root)
  }
  root.render(<StandaloneGlassActionDemo onSweep={options?.onSweep} />)
  return () => {
    root?.unmount()
    roots.delete(container)
  }
}
