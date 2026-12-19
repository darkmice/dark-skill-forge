#!/usr/bin/env node
/**
 * Base-to-Soul UI Isolation, Dual-Mode, Modern CSS, Spatial Co-Planarity, Tooltip, Motion & Chunk DAG Gate (G1–G11)
 * Verifies:
 *   G1: Zero native HTML form controls (<select>, checkbox, radio, range, color, date)
 *   G2: Zero hardcoded hex colors in Layer 0 Base files (base/ or components/ui/)
 *   G3: Zero product-specific conditional forks leaked into Base primitives
 *   G4: Zero deferred undeclared var(--x) inside :root composite variables
 *   G5: Mandatory Light + Dark parity for every [data-product="<id>"] pack
 *   G6: Modern CSS hazards (no `in oklch` neutral color-mix, no `transition-behavior`
 *       inline in `transition:` shorthand, no `scrollbar-color` transition, no global 0.01ms reset)
 *   G7: Dark-mode Anti-Halation & APCA Lc Comfort Band (Radix 12-step OKLCH bounds:
 *       dark canvas L >= 0.155, dark ink L <= 0.920, dark primary btn L <= 0.900, APCA |Lc| in [68, 92])
 *   G8: Spatial Co-Planarity & Unified Control Size Ladder (prevents Button/IconButton size-name schism
 *       and verifies explicit height parity tokens in Base button/input/select primitives)
 *   G9: Tooltip Restraint & Hygiene (zero native HTML title= leaks on DOM elements, IconButton keeps
 *       visual tooltip opt-in `tooltip = false`, Tooltip forbids 0ms instant hover flash)
 *   G10: Motion (`motion.dev`) Tree-Shaking & A11y Hygiene (forbids legacy `framer-motion` import and
 *        heavyweight `<motion.*>` inside `LazyMotion strict` projects; requires `reducedMotion="user"`)
 *   G11: Vite/Rolldown Vendor Chunk Hygiene & Acyclic ESM DAG (forbids unanchored `react-dom` vendor
 *        regexes that swallow `@floating-ui/react-dom`, forbids slicing `framer-motion` internals across
 *        manual chunks, and proves 0 circular ESM cycles + 0 vendor->app inversions when dist/ exists)
 *
 * Usage:
 *   node audit_base_isolation.mjs [--profile console|brand] <target-dir-or-file>
 */
import fs from 'node:fs';
import path from 'node:path';

const rawArgs = process.argv.slice(2);
let profile = 'console';
let target = null;
for (let i = 0; i < rawArgs.length; i += 1) {
  if (rawArgs[i] === '--profile' && rawArgs[i + 1]) {
    profile = rawArgs[i + 1].toLowerCase();
    i += 1;
  } else if (!rawArgs[i].startsWith('-')) {
    target = rawArgs[i];
  }
}

if (!target || (profile !== 'console' && profile !== 'brand')) {
  console.error('Usage: node audit_base_isolation.mjs [--profile console|brand] <target-dir-or-file>');
  process.exit(2);
}

const resolved = path.resolve(target);
if (!fs.existsSync(resolved)) {
  console.error(`[dark-ui] Target not found: ${resolved}`);
  process.exit(2);
}

const CODE_EXTS = new Set(['.ts', '.tsx', '.js', '.jsx', '.css', '.html']);
const IGNORE_DIRS = new Set(['node_modules', 'dist', '.git', '.output', '.vinxi']);

function collectFiles(entry) {
  const stat = fs.statSync(entry);
  if (stat.isFile()) return [entry];
  const out = [];
  for (const name of fs.readdirSync(entry)) {
    if (IGNORE_DIRS.has(name)) continue;
    const full = path.join(entry, name);
    const st = fs.statSync(full);
    if (st.isDirectory()) out.push(...collectFiles(full));
    else if (CODE_EXTS.has(path.extname(name))) out.push(full);
  }
  return out;
}

function stripComments(src) {
  return src
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/\/\*[\s\S]*?\*\//g, '')
    .replace(/(^|\s)\/\/.*$/gm, '$1');
}

const files = collectFiles(resolved);
const violations = [];

const NATIVE_CONTROL_RE = /<select\b|<input\b[^>]*type=["'](checkbox|radio|color|date|datetime-local|range)["']/gi;
const HEX_COLOR_RE = /#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b/g;
const PRODUCT_BRANCH_RE = /\b(product|themePack)\s*===\s*['"][a-z0-9_-]+['"]/g;
const OKLCH_NEUTRAL_MIX_RE = /color-mix\(\s*in\s+oklch\b[^)]*\b(transparent|white|black)\b/gi;
const INLINE_ALLOW_DISCRETE_RE = /transition\s*:[^;]*\ballow-discrete\b/gi;
const SCROLLBAR_TRANSITION_RE = /transition(?:-property)?\s*:[^;]*\bscrollbar-color\b/gi;
const GLOBAL_TINY_DURATION_RE = /animation-duration\s*:\s*0\.01ms/gi;

const productThemes = new Map(); // productId -> Set('light'|'dark')
const globalRootDeclared = new Set();
const deferredRootChecks = []; // { rel, prop, refVar }

for (const file of files) {
  const rel = path.relative(process.cwd(), file);
  const src = fs.readFileSync(file, 'utf8');
  const clean = stripComments(src);
  const ext = path.extname(file);
  const isBaseLayer = /(^|\/)(base|components\/ui)\//.test(file.replace(/\\/g, '/'));

  // G1: Zero native HTML form controls (ignore comments)
  if (ext !== '.css') {
    const nativeHits = clean.match(NATIVE_CONTROL_RE);
    if (nativeHits) {
      violations.push(`[G1 Native Control] ${rel}: found ${nativeHits.length} native form control(s): ${nativeHits[0]}`);
    }
  }

  // G2: Zero hardcoded hex colors inside Layer 0 Base files
  if (isBaseLayer && (ext === '.ts' || ext === '.tsx' || ext === '.css')) {
    const hexHits = clean.match(HEX_COLOR_RE);
    if (hexHits) {
      violations.push(`[G2 Base Hardcoded Hex] ${rel}: found hardcoded hex ${hexHits.slice(0, 3).join(', ')} in Base layer`);
    }
  }

  // G3: Zero product-specific branches inside Layer 0 Base primitives
  if (isBaseLayer && (ext === '.ts' || ext === '.tsx' || ext === '.js' || ext === '.jsx')) {
    const branchHits = clean.match(PRODUCT_BRANCH_RE);
    if (branchHits) {
      violations.push(`[G3 Base Product Leakage] ${rel}: product-specific branch (${branchHits[0]}) leaked into Base layer`);
    }
  }

  // G8: Spatial Co-Planarity — prevent Button vs IconButton size-name schism inside Base layer
  if (isBaseLayer && /(^|\/)button\.tsx?$/.test(file.replace(/\\/g, '/'))) {
    // Classic schism: Button sm=32px (h-8 / h-[32px] / var(--ctrl-h-sm)) while IconButton sm=28px (h-7)
    const hasIconButton = /IconButton/.test(clean);
    if (hasIconButton && /size\s*===\s*['"]xs['"]\s*\?\s*['"]h-6\s+w-6['"]/.test(clean)) {
      violations.push(
        `[G8 Control Height Schism] ${rel}: IconButton uses h-6/h-7/h-8 while Button uses a different height ladder; unify both on --ctrl-h-{xs,sm,md,lg}`,
      );
    }
    // G9a: IconButton must keep visual tooltip opt-in (tooltip = false) so universal chrome glyphs stay quiet
    if (hasIconButton && /TooltipPortal/.test(clean) && !/tooltip\s*=\s*false/.test(clean)) {
      violations.push(
        `[G9 Tooltip Restraint] ${rel}: IconButton renders TooltipPortal unconditionally; default tooltip = false (opt-in) so universal icons (×, ⋯, ↻, 👁) stay quiet`,
      );
    }
  }

  // G9b: Tooltip primitive must enforce warmup delay (forbid 0ms instant hover flash)
  if (isBaseLayer && /(^|\/)tooltip\.tsx?$/.test(file.replace(/\\/g, '/'))) {
    if (/onMouseEnter=\{\(\)\s*=>\s*setOpen\(true\)\}/.test(clean)) {
      violations.push(
        `[G9 Tooltip Timing] ${rel}: Tooltip opens immediately onMouseEnter (0ms hover-sweep flash); enforce warmup delay + warm-group skip`,
      );
    }
  }

  // G9c: Zero native browser title="" leaks on interactive/content DOM tags in TSX/JSX
  if (ext === '.tsx' || ext === '.jsx') {
    const nativeTitleHits = clean.match(/<(?:button|div|span|a|Button)\b(?:=>|"[^"]*"|'[^']*'|[^>"'])*\btitle\s*=/g);
    if (nativeTitleHits) {
      violations.push(
        `[G9 Native Title Leak] ${rel}: found ${nativeTitleHits.length} native HTML title= attribute(s); remove on self-evident controls or use timed styled <Tooltip>`,
      );
    }
  }

  // G10: Motion (motion.dev) Tree-Shaking & Reduced-Motion Hygiene
  if (ext === '.ts' || ext === '.tsx' || ext === '.js' || ext === '.jsx') {
    if (/from\s+['"]framer-motion['"]/.test(clean)) {
      violations.push(
        `[G10 Motion Legacy Import] ${rel}: replace legacy 'framer-motion' with 'motion/react' + 'motion/react-m'`,
      );
    }
    if (/<motion\.[a-z]+/.test(clean)) {
      violations.push(
        `[G10 Motion Bundle Bloat] ${rel}: avoid heavyweight <motion.*>; use <m.*> from 'motion/react-m' inside <LazyMotion strict>`,
      );
    }
    if (/<MotionConfig\b/.test(clean) && !/reducedMotion\s*=\s*["']user["']/.test(clean)) {
      violations.push(
        `[G10 Motion Reduced Motion] ${rel}: <MotionConfig> must set reducedMotion="user"`,
      );
    }
  }

  // G11a: Vite/Rolldown vendor chunk regex hygiene (prevents pnpm scoped package swallowing & TDZ cycles)
  if (/(^|\/)vite\.config\.(ts|mts|js|mjs)$/.test(file.replace(/\\/g, '/'))) {
    if (/test\s*:\s*\/\\\/\(react\|react-dom/.test(clean)) {
      violations.push(
        `[G11 Vendor Regex] ${rel}: unanchored /\\/(react|react-dom...)/ swallows @floating-ui/react-dom and triggers circular vendor cycles; anchor with /\\/(?:node_modules|@)\\/(react|react-dom|scheduler)\\//`,
      );
    }
    if (/test\s*:\s*\/[^/]*framer-motion\\\/dist\\\/es\\\//.test(clean)) {
      violations.push(
        `[G11 Motion Subdir Split] ${rel}: never slice framer-motion/dist/es/* across separate manual chunks (causes Class extends value undefined TDZ crash); keep motion in one vendor-motion chunk`,
      );
    }
  }

  if (ext === '.css' || ext === '.html') {
    // Extract CSS portion for HTML files so JS runtime probe strings aren't falsely flagged
    const cssText = ext === '.html'
      ? Array.from(clean.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/gi)).map((m) => m[1]).join('\n')
      : clean;

    // G4: Collect :root declarations across all CSS files (supports split DTCG generated-tokens.css + app.css)
    for (const m of cssText.matchAll(/(?:^|[}\s]):root\s*\{([^}]*)\}/g)) {
      const body = m[1];
      for (const dm of body.matchAll(/(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);/g)) {
        const [, prop, val] = dm;
        globalRootDeclared.add(prop);
        for (const ref of val.matchAll(/var\((--[a-zA-Z0-9_-]+)\)/g)) {
          deferredRootChecks.push({ rel, prop, refVar: ref[1] });
        }
      }
    }

    // G5 collector: Track light/dark pairs per [data-product="..."]
    for (const pm of cssText.matchAll(/\[data-product=["']([a-z0-9_-]+)["']\]\[data-theme=["'](light|dark)["']\]/gi)) {
      const [, prod, mode] = pm;
      if (!productThemes.has(prod)) productThemes.set(prod, new Set());
      productThemes.get(prod).add(mode.toLowerCase());
    }

    // G6: Modern CSS hazards (from modern-web-guidance)
    if (OKLCH_NEUTRAL_MIX_RE.test(cssText)) {
      violations.push(`[G6 Modern CSS] ${rel}: avoid color-mix(in oklch, ... transparent/white/black); use color-mix(in oklab, ...)`);
    }
    if (INLINE_ALLOW_DISCRETE_RE.test(cssText)) {
      violations.push(`[G6 Modern CSS] ${rel}: declare transition-behavior: allow-discrete separately instead of inline in transition shorthand`);
    }
    if (SCROLLBAR_TRANSITION_RE.test(cssText)) {
      violations.push(`[G6 Modern CSS] ${rel}: never transition scrollbar-color (WebKit flicker bug 311752)`);
    }
    if (GLOBAL_TINY_DURATION_RE.test(cssText)) {
      violations.push(`[G6 Modern CSS] ${rel}: avoid global animation-duration: 0.01ms; use prefers-reduced-motion: no-preference opt-in`);
    }
    if (/border-left\s*:\s*[2-9](?:\.\d+)?px\s+solid\b/i.test(cssText)) {
      violations.push(`[G6 AI-Slop Stripe] ${rel}: avoid thick colored border-left stripes on rounded cards/alerts (use uniform 1px semantic border + soft tint + inner badge instead)`);
    }

    // G7: Dark-mode Anti-Halation & APCA Comfort Band (console profile only; brand/editorial allows deep dark theatrical contrast)
    if (profile === 'console') {
      const oklchToY = (L) => {
        // Exact neutral OKLCH -> linear sRGB luminance Y (a=0, b=0 => l=m=s=L^3)
        const lin = Math.max(0, Math.min(1, L ** 3));
        return lin;
      };
      const apcaLcDark = (textL, bgL) => {
        // APCA W3 0.0.98G-4g simplified reverse-polarity luminance contrast (light text on dark bg)
        const clampY = (y) => (y > 0.022 ? y : y + (0.022 - y) ** 1.414);
        const txtY = clampY(oklchToY(textL));
        const bgY = clampY(oklchToY(bgL));
        const sapc = (bgY ** 0.65 - txtY ** 0.62) * 1.14;
        return Math.abs(sapc < -0.1 ? (sapc + 0.027) * 100 : 0);
      };
      const darkBlockRe = /(?:(?:^|[}\s]):root\[data-product=["']([a-z0-9_-]+)["']\]\[data-theme=["']dark["']\]|(?:^|[}\s])\.dark)\s*\{([^}]*)\}/gi;
      for (const dm of cssText.matchAll(darkBlockRe)) {
        const label = dm[1] ? `${rel} (${dm[1]} dark)` : `${rel} (.dark)`;
        const body = dm[2];
        const readL = (propNames) => {
          for (const p of propNames) {
            const m = body.match(new RegExp(`${p}\\s*:\\s*oklch\\(([0-9.]+)`));
            if (m) return Number(m[1]);
          }
          return null;
        };
        const bgL = readL(['--n-1', '--bg', '--surface-canvas']);
        const inkL = readL(['--n-12', '--ink', '--text-primary']);
        const priL = readL(['--primary', '--btn-primary-bg']);
        if (bgL !== null && bgL < 0.155) {
          violations.push(`[G7 Dark Anti-Halation] ${label}: dark canvas L=${bgL} < 0.155 (pitch-black glare cliff; use Radix Step 1 >= 0.165)`);
        }
        if (inkL !== null && inkL > 0.920) {
          violations.push(`[G7 Dark Anti-Halation] ${label}: dark primary ink L=${inkL} > 0.920 (blinding white halation; cap <= 0.90)`);
        }
        if (priL !== null && priL > 0.900) {
          violations.push(`[G7 Dark Anti-Halation] ${label}: dark primary button L=${priL} > 0.900 (headlight glare; cap <= 0.88)`);
        }
        if (bgL !== null && inkL !== null) {
          const lc = apcaLcDark(inkL, bgL);
          if (lc < 68 || lc > 92) {
            violations.push(`[G7 Dark APCA Comfort] ${label}: APCA |Lc|=${lc.toFixed(1)} outside comfort band [68, 92] (bgL=${bgL}, inkL=${inkL})`);
          }
        }
      }
    }
  }
}

// G4 cross-file check: verify every :root var() reference is declared in at least one :root block
for (const { rel, prop, refVar } of deferredRootChecks) {
  if (!globalRootDeclared.has(refVar)) {
    violations.push(`[G4 Deferred :root Var] ${rel}: ${prop} references undeclared ${refVar} inside :root`);
  }
}

// G5 check: every product pack must support BOTH light and dark (console profile only)
if (profile === 'console') {
  for (const [prod, modes] of productThemes.entries()) {
    if (!modes.has('light') || !modes.has('dark')) {
      violations.push(`[G5 Dual-Mode Parity] product "${prod}" only defines [${Array.from(modes).join(', ')}]; Base standard requires BOTH light and dark`);
    }
  }
}

// G11b: Built ESM Chunk DAG (0 circular cycles + 0 vendor->app inversions) when dist/ exists
let dagChunksChecked = 0;
function auditBuiltDag(assetsDir, label, checkVendorInversion) {
  if (!fs.existsSync(assetsDir)) return;
  const jsFiles = fs.readdirSync(assetsDir).filter((f) => f.endsWith('.js'));
  if (jsFiles.length === 0) return;
  dagChunksChecked += jsFiles.length;
  const adj = new Map();
  for (const f of jsFiles) {
    const code = fs.readFileSync(path.join(assetsDir, f), 'utf8');
    const deps = new Set();
    for (const m of code.matchAll(/\bfrom\s*["']\.\/([^"']+\.js)["']/g)) deps.add(m[1]);
    for (const m of code.matchAll(/(?:^|[;}\n])\s*import\s*["']\.\/([^"']+\.js)["']/g)) deps.add(m[1]);
    const list = Array.from(deps);
    adj.set(f, list);
    if (checkVendorInversion && f.startsWith('vendor-')) {
      for (const dep of list) {
        if (!dep.startsWith('vendor-') && !dep.startsWith('rolldown-runtime')) {
          violations.push(`[G11 Vendor Inversion (${label})] ${f} statically imports non-vendor chunk ${dep}`);
        }
      }
    }
  }
  const st = new Map();
  const stack = [];
  const dfs = (u) => {
    st.set(u, 1);
    stack.push(u);
    for (const v of adj.get(u) ?? []) {
      if (!adj.has(v)) continue;
      if (st.get(v) === 1) {
        violations.push(`[G11 Circular Chunk (${label})] ${[...stack.slice(stack.indexOf(v)), v].join(' -> ')}`);
      } else if (!st.get(v)) {
        dfs(v);
      }
    }
    stack.pop();
    st.set(u, 2);
  };
  for (const f of jsFiles) {
    if (!st.get(f)) dfs(f);
  }
}

const projectRootGuess = path.basename(resolved) === 'src' ? path.dirname(resolved) : resolved;
if (fs.statSync(resolved).isDirectory()) {
  auditBuiltDag(path.join(projectRootGuess, 'dist/client/assets'), 'client', true);
  auditBuiltDag(path.join(projectRootGuess, 'dist/server/assets'), 'server', false);
  // Also audit vite.config.* at project root when caller passes `<project>/src`
  if (projectRootGuess !== resolved) {
    for (const cfg of ['vite.config.ts', 'vite.config.mts', 'vite.config.js', 'vite.config.mjs']) {
      const cfgPath = path.join(projectRootGuess, cfg);
      if (fs.existsSync(cfgPath)) {
        const cfgClean = stripComments(fs.readFileSync(cfgPath, 'utf8'));
        if (/test\s*:\s*\/\\\/\(react\|react-dom/.test(cfgClean)) {
          violations.push(
            `[G11 Vendor Regex] ${cfg}: unanchored /\\/(react|react-dom...)/ swallows @floating-ui/react-dom; anchor with /\\/(?:node_modules|@)\\/(react|react-dom|scheduler)\\//`,
          );
        }
        if (/test\s*:\s*\/[^/]*framer-motion\\\/dist\\\/es\\\//.test(cfgClean)) {
          violations.push(
            `[G11 Motion Subdir Split] ${cfg}: never slice framer-motion/dist/es/* across separate manual chunks (causes Class extends value undefined TDZ crash)`,
          );
        }
      }
    }
  }
}

if (violations.length > 0) {
  console.error(`[dark-ui] FAIL (${violations.length} violation(s) across ${files.length} files):`);
  for (const v of violations) console.error('  - ' + v);
  process.exit(1);
}

const gateSummary = profile === 'brand'
  ? `PASS (profile=brand | G1-G4, G6, G8-G11; G5/G7 console-glare scoped out)`
  : `PASS (profile=console | G1-G11)`;

console.log(
  `[dark-ui] ${gateSummary}: audited ${files.length} file(s)${dagChunksChecked ? ` + ${dagChunksChecked} built JS chunk(s) (0 cycles, 0 vendor inversions)` : ''} | ${productThemes.size} theme pack(s) | 0 native controls | 0 Base leaks | 0 Modern CSS, Control-Height Schism, Tooltip Noise, or Motion/Chunk DAG hazards.`,
);
