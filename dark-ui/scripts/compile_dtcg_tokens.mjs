#!/usr/bin/env node
/**
 * base-to-soul-ui Cross-Platform DTCG Token Compiler (Web CSS + macOS SwiftUI)
 *
 * Single Source of Truth -> Dual-Target Compilation + Mathematical Verification:
 *   1. Parses W3C DTCG JSON (`tokens/aipod.tokens.json`)
 *   2. Proves WCAG 2.1 AA (>= 4.5:1) & Dark APCA Anti-Halation comfort band (|Lc| in [68, 92])
 *   3. Solves 2nd-order damped harmonic oscillator ODEs into exact CSS `linear(...)` physics springs
 *      AND exact SwiftUI `Animation.interpolatingSpring(mass:stiffness:damping:)` parameters
 *   4. Emits:
 *      - Web CSS (`--css-out`): `:root` + `.dark` OKLCH variables + concentric radii + physics springs
 *      - macOS SwiftUI (`--swift-out`): `AIPodDesignTokens` adaptive Light/Dark `Color` + `CGFloat` + `Animation`
 */
import fs from 'node:fs'
import path from 'node:path'

function parseArgs(argv) {
  const out = {}
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i]
    if (k.startsWith('--')) {
      const next = argv[i + 1]
      if (next && !next.startsWith('--')) {
        out[k.slice(2)] = next
        i++
      } else {
        out[k.slice(2)] = true
      }
    }
  }
  return out
}

function parseOklch(str) {
  const m = String(str)
    .trim()
    .match(/^oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)(?:\s*\/\s*([\d.]+))?\s*\)$/)
  if (!m) throw new Error(`Invalid OKLCH token value: ${str}`)
  return {
    L: parseFloat(m[1]),
    C: parseFloat(m[2]),
    h: parseFloat(m[3]),
    a: m[4] !== undefined ? parseFloat(m[4]) : 1,
  }
}

function oklchToSrgb({ L, C, h, a = 1 }) {
  const rad = (h * Math.PI) / 180
  const okA = C * Math.cos(rad)
  const okB = C * Math.sin(rad)

  const l_ = L + 0.3963377774 * okA + 0.2158037573 * okB
  const m_ = L - 0.1055613458 * okA - 0.0638541728 * okB
  const s_ = L - 0.0894841775 * okA - 1.2914855480 * okB

  const l = l_ * l_ * l_
  const m = m_ * m_ * m_
  const s = s_ * s_ * s_

  const rLin = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
  const gLin = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
  const bLin = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s

  const gamma = (u) => {
    const c = Math.max(0, Math.min(1, u))
    return c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055
  }

  return {
    r: gamma(rLin),
    g: gamma(gLin),
    b: gamma(bLin),
    a,
    rLin: Math.max(0, Math.min(1, rLin)),
    gLin: Math.max(0, Math.min(1, gLin)),
    bLin: Math.max(0, Math.min(1, bLin)),
  }
}

function luminance(rgb) {
  return 0.2126 * rgb.rLin + 0.7152 * rgb.gLin + 0.0722 * rgb.bLin
}

function wcagContrast(fg, bg) {
  const l1 = luminance(fg)
  const l2 = luminance(bg)
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05)
}

function apcaLc(txt, bg) {
  const toY = (c) => 0.2126729 * Math.pow(c.r, 2.4) + 0.7151522 * Math.pow(c.g, 2.4) + 0.0721750 * Math.pow(c.b, 2.4)
  let Ytxt = toY(txt)
  let Ybg = toY(bg)
  if (Ytxt < 0.022) Ytxt += Math.pow(0.022 - Ytxt, 1.414)
  if (Ybg < 0.022) Ybg += Math.pow(0.022 - Ybg, 1.414)
  if (Ybg > Ytxt) {
    const s = (Math.pow(Ybg, 0.56) - Math.pow(Ytxt, 0.57)) * 1.14
    return s < 0.1 ? 0 : (s - 0.027) * 100
  }
  const s = (Math.pow(Ybg, 0.65) - Math.pow(Ytxt, 0.62)) * 1.14
  return s > -0.1 ? 0 : (s + 0.027) * 100
}

/**
 * Exact 2nd-order damped harmonic oscillator ODE -> CSS linear(...) easing string.
 * m * x'' + c * x' + k * (x - 1) = 0, x(0) = 0, x'(0) = 0
 */
function solveSpringLinearCss({ mass = 1, stiffness = 380, damping = 28, durationMs = 420 }, samples = 28) {
  const w0 = Math.sqrt(stiffness / mass)
  const zeta = damping / (2 * Math.sqrt(stiffness * mass))
  const totalS = durationMs / 1000
  const vals = []

  for (let i = 0; i <= samples; i++) {
    const t = (i / samples) * totalS
    let x
    if (zeta < 1) {
      const wd = w0 * Math.sqrt(1 - zeta * zeta)
      x = 1 - Math.exp(-zeta * w0 * t) * (Math.cos(wd * t) + (zeta * w0 / wd) * Math.sin(wd * t))
    } else if (Math.abs(zeta - 1) < 1e-6) {
      x = 1 - Math.exp(-w0 * t) * (1 + w0 * t)
    } else {
      const r1 = -w0 * (zeta - Math.sqrt(zeta * zeta - 1))
      const r2 = -w0 * (zeta + Math.sqrt(zeta * zeta - 1))
      x = 1 - (r2 * Math.exp(r1 * t) - r1 * Math.exp(r2 * t)) / (r2 - r1)
    }
    if (i === 0) x = 0
    if (i === samples) x = 1
    vals.push(Number(x.toFixed(4)))
  }
  return `linear(${vals.join(', ')})`
}

const CSS_MAP = [
  ['surface.canvas', '--surface-canvas'],
  ['surface.sidebar', '--surface-sidebar'],
  ['surface.toolbar', '--surface-toolbar'],
  ['surface.card', '--surface-card'],
  ['surface.inspector', '--surface-inspector'],
  ['surface.elevated', '--surface-elevated'],
  ['surface.fill', '--surface-fill'],
  ['surface.fillHover', '--surface-fill-hover'],
  ['surface.fillPress', '--surface-fill-press'],
  ['surface.segment', '--surface-segment'],
  ['surface.rowHover', '--surface-row-hover'],
  ['text.primary', '--text-primary'],
  ['text.secondary', '--text-secondary'],
  ['text.tertiary', '--text-tertiary'],
  ['border.hairline', '--hairline'],
  ['border.hairlineStrong', '--hairline-strong'],
  ['border.specularTop', '--specular-top'],
  ['action.primaryBg', '--btn-primary-bg'],
  ['action.primaryBgHover', '--btn-primary-bg-hover'],
  ['action.primaryFg', '--btn-primary-fg'],
  ['action.accent', '--accent'],
  ['action.accentHover', '--accent-hover'],
  ['action.accentSoft', '--accent-soft'],
  ['action.accentRing', '--accent-ring'],
  ['action.ringBorder', '--ring-border'],
  ['status.ok', '--status-ok'],
  ['status.okBg', '--status-ok-bg'],
  ['status.okStroke', '--status-ok-stroke'],
  ['status.warn', '--status-warn'],
  ['status.warnBg', '--status-warn-bg'],
  ['status.warnStroke', '--status-warn-stroke'],
  ['status.danger', '--status-danger'],
  ['status.dangerBg', '--status-danger-bg'],
  ['status.dangerStroke', '--status-danger-stroke'],
  ['status.info', '--status-info'],
  ['status.infoBg', '--status-info-bg'],
  ['status.infoStroke', '--status-info-stroke'],
  ['status.muted', '--status-muted'],
  ['status.mutedBg', '--status-muted-bg'],
  ['status.mutedStroke', '--status-muted-stroke'],
  ['bar.ok', '--bar-ok'],
  ['bar.info', '--bar-info'],
  ['bar.warn', '--bar-warn'],
  ['bar.danger', '--bar-danger'],
  ['bar.muted', '--bar-muted'],
]

function getNested(obj, dotted) {
  return dotted.split('.').reduce((acc, k) => (acc ? acc[k] : undefined), obj)
}

function generateCss(dtcg, snappyCss, gentleCss) {
  const lines = [
    '/* ==========================================================================',
    `   AUTO-GENERATED FROM W3C DTCG SINGLE SOURCE OF TRUTH (${dtcg.meta.product} v${dtcg.meta.version})`,
    '   DO NOT HAND-EDIT: run `pnpm run tokens:build` to recompile Web + SwiftUI.',
    '   ========================================================================== */',
    '',
    ':root {',
    '  color-scheme: light;',
  ]
  for (const [key, cssVar] of CSS_MAP) {
    const val = getNested(dtcg.color.light, key)?.$value
    if (!val) throw new Error(`Missing light token: ${key}`)
    lines.push(`  ${cssVar}: ${val};`)
  }
  lines.push(
    '',
    `  --radius-card: ${dtcg.radius.card.$value}px;`,
    `  --radius-group: ${dtcg.radius.group.$value}px;`,
    `  --radius-control: ${dtcg.radius.control.$value}px;`,
    `  --radius-pill: ${dtcg.radius.pill.$value}px;`,
    '',
    `  --sp-xs: ${dtcg.spacing.xs.$value}px;`,
    `  --sp-sm: ${dtcg.spacing.sm.$value}px;`,
    `  --sp-md: ${dtcg.spacing.md.$value}px;`,
    `  --sp-lg: ${dtcg.spacing.lg.$value}px;`,
    `  --sp-xl: ${dtcg.spacing.xl.$value}px;`,
    '',
    `  --motion-fast: ${dtcg.motion.durationFastMs.$value}ms;`,
    `  --motion-base: ${dtcg.motion.durationBaseMs.$value}ms;`,
    `  --motion-slow: ${dtcg.motion.durationSlowMs.$value}ms;`,
    `  --motion-spring-duration: ${dtcg.motion.springSnappy.$value.durationMs}ms;`,
    `  --motion-spring: ${snappyCss};`,
    `  --motion-spring-gentle-duration: ${dtcg.motion.springGentle.$value.durationMs}ms;`,
    `  --motion-spring-gentle: ${gentleCss};`,
    '}',
    '',
    '.dark {',
    '  color-scheme: dark;',
  )
  for (const [key, cssVar] of CSS_MAP) {
    const val = getNested(dtcg.color.dark, key)?.$value
    if (!val) throw new Error(`Missing dark token: ${key}`)
    lines.push(`  ${cssVar}: ${val};`)
  }
  lines.push('}', '')
  return lines.join('\n')
}

const SWIFT_COLOR_MAP = [
  ['surface.canvas', 'surfaceCanvas'],
  ['surface.sidebar', 'surfaceSidebar'],
  ['surface.card', 'surfaceCard'],
  ['surface.inspector', 'surfaceInspector'],
  ['surface.elevated', 'surfaceElevated'],
  ['surface.fill', 'surfaceFill'],
  ['surface.fillHover', 'surfaceFillHover'],
  ['text.primary', 'textPrimary'],
  ['text.secondary', 'textSecondary'],
  ['text.tertiary', 'textTertiary'],
  ['border.hairline', 'hairline'],
  ['border.hairlineStrong', 'hairlineStrong'],
  ['action.primaryBg', 'primaryButtonBg'],
  ['action.primaryFg', 'primaryButtonFg'],
  ['action.accent', 'accent'],
  ['action.accentSoft', 'accentSoft'],
  ['status.ok', 'statusOk'],
  ['status.warn', 'statusWarn'],
  ['status.danger', 'statusDanger'],
  ['status.info', 'statusInfo'],
]

function fmtF(n) {
  return Number(n.toFixed(4))
}

function generateSwift(dtcg) {
  const snappy = dtcg.motion.springSnappy.$value
  const gentle = dtcg.motion.springGentle.$value

  const colorProps = SWIFT_COLOR_MAP.map(([key, swiftName]) => {
    const lRgb = oklchToSrgb(parseOklch(getNested(dtcg.color.light, key).$value))
    const dRgb = oklchToSrgb(parseOklch(getNested(dtcg.color.dark, key).$value))
    return `        public static var ${swiftName}: Color { adaptive(light: (${fmtF(lRgb.r)}, ${fmtF(lRgb.g)}, ${fmtF(lRgb.b)}, ${fmtF(lRgb.a)}), dark: (${fmtF(dRgb.r)}, ${fmtF(dRgb.g)}, ${fmtF(dRgb.b)}, ${fmtF(dRgb.a)})) }`
  }).join('\n')

  return `// AUTO-GENERATED FROM W3C DTCG SINGLE SOURCE OF TRUTH (${dtcg.meta.product} v${dtcg.meta.version})
// DO NOT HAND-EDIT: recompile via base-to-soul-ui/scripts/compile_dtcg_tokens.mjs
// Shared perceptually uniform Radix 12-Step OKLCH + APCA Anti-Halation Light/Dark palette,
// concentric radii, spacing rhythm, and 2nd-order spring physics synced 1:1 with Web CSS.

import SwiftUI
import AppKit

public enum AIPodDesignTokens {
    public enum Colors {
${colorProps}

        private static func adaptive(
            light: (CGFloat, CGFloat, CGFloat, CGFloat),
            dark: (CGFloat, CGFloat, CGFloat, CGFloat)
        ) -> Color {
            let ns = NSColor(name: nil) { appearance in
                let isDark = appearance.bestMatch(from: [.darkAqua, .aqua]) == .darkAqua
                let c = isDark ? dark : light
                return NSColor(srgbRed: c.0, green: c.1, blue: c.2, alpha: c.3)
            }
            return Color(nsColor: ns)
        }
    }

    public enum Radius {
        public static let card: CGFloat = ${dtcg.radius.card.$value}
        public static let group: CGFloat = ${dtcg.radius.group.$value}
        public static let control: CGFloat = ${dtcg.radius.control.$value}
        public static let pill: CGFloat = ${dtcg.radius.pill.$value}
    }

    public enum Spacing {
        public static let xs: CGFloat = ${dtcg.spacing.xs.$value}
        public static let sm: CGFloat = ${dtcg.spacing.sm.$value}
        public static let md: CGFloat = ${dtcg.spacing.md.$value}
        public static let lg: CGFloat = ${dtcg.spacing.lg.$value}
        public static let xl: CGFloat = ${dtcg.spacing.xl.$value}
    }

    public enum Motion {
        public static let fastDuration: Double = ${(dtcg.motion.durationFastMs.$value / 1000).toFixed(3)}
        public static let baseDuration: Double = ${(dtcg.motion.durationBaseMs.$value / 1000).toFixed(3)}
        public static let slowDuration: Double = ${(dtcg.motion.durationSlowMs.$value / 1000).toFixed(3)}

        public static var springSnappy: Animation {
            .interpolatingSpring(mass: ${snappy.mass}, stiffness: ${snappy.stiffness}, damping: ${snappy.damping})
        }

        public static var springGentle: Animation {
            .interpolatingSpring(mass: ${gentle.mass}, stiffness: ${gentle.stiffness}, damping: ${gentle.damping})
        }
    }
}
`
}

function main() {
  const args = parseArgs(process.argv.slice(2))
  if (!args.input) {
    console.error('Usage: compile_dtcg_tokens.mjs --input <tokens.json> [--css-out <file.css>] [--swift-out <file.swift>]')
    process.exit(1)
  }

  const dtcg = JSON.parse(fs.readFileSync(args.input, 'utf8'))

  // Mathematical Proof Gate: WCAG 2.1 AA + Dark APCA Anti-Halation Comfort Band
  const lightCanvas = oklchToSrgb(parseOklch(dtcg.color.light.surface.canvas.$value))
  const lightInk = oklchToSrgb(parseOklch(dtcg.color.light.text.primary.$value))
  const darkCanvas = oklchToSrgb(parseOklch(dtcg.color.dark.surface.canvas.$value))
  const darkInk = oklchToSrgb(parseOklch(dtcg.color.dark.text.primary.$value))

  const lightWcag = wcagContrast(lightInk, lightCanvas)
  const darkWcag = wcagContrast(darkInk, darkCanvas)
  const darkApca = apcaLc(darkInk, darkCanvas)
  const absDarkApca = Math.abs(darkApca)

  if (lightWcag < 4.5) throw new Error(`Light WCAG failed: ${lightWcag.toFixed(2)}:1 < 4.5:1`)
  if (darkWcag < 4.5) throw new Error(`Dark WCAG failed: ${darkWcag.toFixed(2)}:1 < 4.5:1`)
  if (absDarkApca < 68 || absDarkApca > 92) {
    throw new Error(`Dark APCA out of anti-halation comfort band [68, 92]: Lc ${darkApca.toFixed(1)}`)
  }

  const snappyCss = solveSpringLinearCss(dtcg.motion.springSnappy.$value)
  const gentleCss = solveSpringLinearCss(dtcg.motion.springGentle.$value)

  if (args['css-out']) {
    const css = generateCss(dtcg, snappyCss, gentleCss)
    fs.mkdirSync(path.dirname(args['css-out']), { recursive: true })
    fs.writeFileSync(args['css-out'], css, 'utf8')
    console.log(`[dtcg] Emitted Web CSS -> ${args['css-out']} (${CSS_MAP.length * 2} dual-mode color tokens + 2 linear() springs)`)
  }

  if (args['swift-out']) {
    const swift = generateSwift(dtcg)
    fs.mkdirSync(path.dirname(args['swift-out']), { recursive: true })
    fs.writeFileSync(args['swift-out'], swift, 'utf8')
    console.log(`[dtcg] Emitted SwiftUI -> ${args['swift-out']} (${SWIFT_COLOR_MAP.length} adaptive Light/Dark Colors + Motion)`)
  }

  console.log(
    `[dtcg] PROOF PASS: Light WCAG ${lightWcag.toFixed(2)}:1 | Dark WCAG ${darkWcag.toFixed(2)}:1 | Dark APCA Lc ${darkApca.toFixed(1)} (comfort band 68–92)`,
  )
}

main()
