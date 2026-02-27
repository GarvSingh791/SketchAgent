/**
 * Utilities for building the live preview iframe from generated project files.
 *
 * Core idea: bundle ALL component files as window globals, then render the
 * main page component which references them.  This lets the preview iframe
 * render multi-file Next.js projects without a real bundler.
 */

import type { GeneratedFile } from "./types";

/* ------------------------------------------------------------------ */
/*  unescapeFileContent — fix JSON-encoded file content                */
/* ------------------------------------------------------------------ */

/**
 * Detect and fix file content that is still JSON-escaped (literal \n instead
 * of real newlines).  This is a frontend safety-net — the backend should
 * already have unescaped, but content coming through WebSocket or REST may
 * still be double-encoded.
 */
export function unescapeFileContent(content: string): string {
  if (!content) return content;

  const stripped = content.trim();

  // Case 1: Wrapped in quotes (JSON string literal)
  if (stripped.startsWith('"') && stripped.endsWith('"') && stripped.length > 2) {
    try {
      const parsed = JSON.parse(stripped);
      if (typeof parsed === "string" && parsed.includes("\n")) return parsed;
    } catch {
      // fall through
    }
  }

  // Case 2: Heuristic — many \\n but few real newlines
  const realNewlines = (content.match(/\n/g) || []).length;
  const escapedNewlines = (content.match(/\\n/g) || []).length;

  if (escapedNewlines > 3 && realNewlines <= Math.max(2, Math.floor(escapedNewlines / 10))) {
    let work = content;
    // Strip wrapper artifacts
    if (work.endsWith('"}')) work = work.slice(0, -2);
    else if (work.endsWith('"')) work = work.slice(0, -1);
    if (work.startsWith('"')) work = work.slice(1);

    try {
      return JSON.parse(`"${work}"`);
    } catch {
      return work
        .replace(/\\n/g, "\n")
        .replace(/\\"/g, '"')
        .replace(/\\t/g, "\t")
        .replace(/\\'/g, "'")
        .replace(/\\\\/g, "\\");
    }
  }

  return content;
}

/* ------------------------------------------------------------------ */
/*  findMainPage                                                       */
/* ------------------------------------------------------------------ */

const MAIN_PAGE_PRIORITY = [
  "app/page.tsx",
  "src/app/page.tsx",
  "page.tsx",
  "index.tsx",
  "src/pages/index.tsx",
  "pages/index.tsx",
  "app/page.jsx",
  "src/app/page.jsx",
  "page.jsx",
  "index.jsx",
  "src/pages/index.jsx",
  "pages/index.jsx",
  "app/page.js",
  "src/app/page.js",
  "page.js",
  "index.js",
  "src/pages/index.js",
  "pages/index.js",
];

function isRedirectOnly(content: string): boolean {
  return /\bredirect\s*\(/.test(content) && !/</.test(content);
}

/**
 * Extract the redirect target from a redirect-only page.
 * e.g.  redirect("/login")  →  "/login"
 */
function extractRedirectTarget(content: string): string | null {
  const m = content.match(/redirect\s*\(\s*["']([^"']+)["']\s*\)/);
  return m ? m[1] : null;
}

/**
 * Find the main renderable page from the generated project.
 * 1. Check priority list (app/page.tsx etc.), skip redirect-only files but
 *    follow the redirect to find the actual content page.
 * 2. Fall back to any /page.tsx with JSX content.
 * 3. Fall back to any .tsx/.jsx with content.
 */
export function findMainPage(files: GeneratedFile[]): GeneratedFile | null {
  // First pass — priority list
  for (const candidate of MAIN_PAGE_PRIORITY) {
    const normalized = candidate.replace(/\\/g, "/");
    const match = files.find((f) => {
      const p = f.path.replace(/\\/g, "/");
      return p === normalized || p.endsWith("/" + normalized);
    });
    if (match) {
      if (!isRedirectOnly(match.content)) return match;
      // Follow redirect
      const target = extractRedirectTarget(match.content);
      if (target) {
        const routePath = target.replace(/^\//, "");
        const redirectPage = files.find((f) => {
          const p = f.path.replace(/\\/g, "/");
          return (
            p === `app/${routePath}/page.tsx` ||
            p === `src/app/${routePath}/page.tsx` ||
            p.endsWith(`/${routePath}/page.tsx`)
          );
        });
        if (redirectPage && !isRedirectOnly(redirectPage.content)) return redirectPage;
      }
    }
  }

  // Second pass — any page.tsx with content
  const contentPage = files.find(
    (f) =>
      (f.path.endsWith("/page.tsx") || f.path.endsWith("/page.jsx") || f.path.endsWith("/page.js")) &&
      !isRedirectOnly(f.content)
  );
  if (contentPage) return contentPage;

  // Third pass — any component-like tsx/jsx
  return (
    files.find(
      (f) =>
        (f.path.endsWith(".tsx") || f.path.endsWith(".jsx") || f.path.endsWith(".js")) &&
        !isRedirectOnly(f.content) &&
        !f.path.includes("layout") &&
        !f.path.includes("config") &&
        /</.test(f.content)
    ) ?? null
  );
}

/* ------------------------------------------------------------------ */
/*  stripTypeScript                                                    */
/* ------------------------------------------------------------------ */

/**
 * Strip TypeScript syntax to produce runnable JavaScript.
 * Carefully avoids eating JSX angle-brackets.
 */
export function stripTypeScript(code: string): string {
  let result = code;

  // Remove 'use client' / "use client" directives
  result = result.replace(/^\s*['"]use client['"];?\s*$/gm, "");

  // Remove import type statements (full line)
  result = result.replace(/import\s+type\s+\{[^}]*\}\s+from\s+[^;]+;?\s*/g, "");
  // Remove inline type imports:  import { type Foo, Bar } → import { Bar }
  result = result.replace(/,?\s*type\s+\w+\s*,?/g, (m) => {
    // If it was ", type Foo" remove the comma too
    return m.startsWith(",") ? "" : "";
  });

  // Remove export type { ... } re-exports
  result = result.replace(/export\s+type\s+\{[^}]*\}\s*(from\s+[^;]+)?;?\s*/g, "");

  // Remove interface declarations (multi-line)
  result = result.replace(
    /^\s*(?:export\s+)?interface\s+\w+(?:\s+extends\s+[\w.,\s<>]+)?\s*\{[\s\S]*?^\s*\}\s*$/gm,
    ""
  );

  // Remove type alias declarations
  result = result.replace(
    /^\s*(?:export\s+)?type\s+\w+\s*(?:<[^>]*>)?\s*=\s*[\s\S]*?(?:;|\n(?=\n|\s*(?:export|import|const|let|var|function|class|\/\/|\/\*)))/gm,
    ""
  );

  // Remove function parameter type annotations — `: string`, `: React.FC<Props>`, etc.
  // Careful: only match annotations followed by , ) = ] } (not JSX < >)
  result = result.replace(
    /:\s*(?:React\.(?:FC|ReactNode|ChangeEvent|FormEvent|MouseEvent|KeyboardEvent)\s*(?:<[^>]*>)?|JSX\.Element|string|number|boolean|void|any|never|null|undefined|(?:[\w.]+(?:\[\])?)(?:\s*\|\s*[\w.]+(?:\[\])?)*)(?=\s*[=,)\]\}])/g,
    ""
  );

  // Remove as Type casts
  result = result.replace(/\s+as\s+(?:const|[\w\[\]<>|&\s,.]+)(?=[\s;,)\]\}])/g, "");

  // Remove React.FC<Props>, React.FC type annotations from const declarations
  result = result.replace(
    /:\s*React\.\w+(?:<[^>]*>)?\s*(?==)/g,
    " "
  );

  // Remove generic params from ONLY React-specific patterns (not JSX tags)
  // Match: React.FC<FooProps>, useState<string>, etc.
  result = result.replace(
    /(?:React\.\w+|useState|useRef|useCallback|useMemo|useContext|FormEvent|ChangeEvent|MouseEvent)<[^>]*>/g,
    (m) => {
      const fnName = m.split("<")[0];
      return fnName;
    }
  );

  return result.trim();
}

/* ------------------------------------------------------------------ */
/*  Multi-file bundling helpers                                        */
/* ------------------------------------------------------------------ */

/**
 * Extract the component name from a file's default export.
 * Handles: export default function Foo, export default Foo, const Foo … export default Foo
 */
function extractDefaultExportName(code: string): string | null {
  // export default function Foo(
  const m1 = code.match(/export\s+default\s+function\s+(\w+)/);
  if (m1) return m1[1];

  // const Foo = ... ; export default Foo
  const m2 = code.match(/export\s+default\s+(\w+)\s*;?/);
  if (m2 && m2[1] !== "function") return m2[1];

  return null;
}

/**
 * Derive a component name from the file path (fallback).
 * app/components/LoginForm.tsx  →  LoginForm
 */
function nameFromPath(filePath: string): string {
  const base = filePath.replace(/\\/g, "/").split("/").pop() ?? "Component";
  return base.replace(/\.(tsx?|jsx?)$/, "");
}

/**
 * Check if a file is a component/utility (not config, not the main page).
 */
function isComponentFile(f: GeneratedFile, mainFilePath: string): boolean {
  const p = f.path.replace(/\\/g, "/");
  if (p === mainFilePath) return false;
  // Skip config/scaffold files
  if (
    p.endsWith("layout.tsx") ||
    p.endsWith("globals.css") ||
    p.endsWith(".json") ||
    p.endsWith(".mjs") ||
    (p.endsWith(".js") && !p.endsWith("page.js") && !p.endsWith("/page.js")) ||
    p.endsWith(".css") ||
    p.endsWith("config.ts") ||
    p.includes("route.ts")
  ) {
    return false;
  }
  // Must be tsx/jsx and contain JSX or export
  if (!p.endsWith(".tsx") && !p.endsWith(".jsx") && !p.endsWith(".ts") && !p.endsWith(".js")) return false;
  if (isRedirectOnly(f.content)) return false;
  return true;
}

/**
 * Prepare a single component file for injection into the iframe.
 * Returns JS code that registers the component as `window.__components.Name`.
 */
function prepareComponentCode(file: GeneratedFile): {
  name: string;
  jsCode: string;
} {
  const exportName = extractDefaultExportName(file.content) || nameFromPath(file.path);
  let code = stripTypeScript(file.content);

  // Mock all imports — replace with references to window globals
  code = code
    .replace(
      /import\s+.*?\s+from\s+['"]react['"];?\s*/g,
      "const { useState, useEffect, useCallback, useMemo, useRef, useContext, createContext, Fragment } = React;\n"
    )
    .replace(/import\s+.*?\s+from\s+['"]next\/[^'"]+['"];?\s*/g, "")
    .replace(/import\s+.*?\s+from\s+['"]lucide-react['"];?\s*/g, "")
    .replace(/import\s+.*?\s+from\s+['"]react-dom[^'"]*['"];?\s*/g, "")
    // Replace component imports with window.__components references
    .replace(
      /import\s+(\w+)\s+from\s+['"][^'"]+['"];?\s*/g,
      (_, name) =>
        `const ${name} = window.__components?.["${name}"] || ((props) => React.createElement('div', {className:'p-2 border border-dashed border-gray-300 rounded text-gray-400 text-sm'}, '${name}'));\n`
    )
    // Map named imports { Foo, Bar } to window.__components references
    .replace(
      /import\s+\{([^}]+)\}\s+from\s+['"][^'"]+['"];?\s*/g,
      (_, names) => {
        return names
          .split(",")
          .map((n: string) => n.trim())
          .filter((n: string) => n && !n.startsWith("type "))
          .map(
            (n: string) =>
              `const ${n} = window.__components?.["${n}"] || ((props) => React.createElement('div', {className:'p-2 border border-dashed border-gray-300 rounded text-gray-400 text-sm'}, '${n}'));\n`
          )
          .join("");
      }
    )
    .replace(/import\s+['"][^'"]+['"];?\s*/g, "");

  // Convert default export to window.__components registration
  code = code
    .replace(
      /export\s+default\s+function\s+(\w+)/g,
      `window.__components["${exportName}"] = function ${exportName}`
    )
    .replace(
      /export\s+default\s+(\w+)\s*;?/g,
      `window.__components["${exportName}"] = $1;`
    );

  // Remove other export keywords (named exports)
  code = code.replace(/export\s+(?!default)/g, "");

  return { name: exportName, jsCode: code };
}

/**
 * Prepare the main page code, replacing component imports with window.__components refs.
 */
function prepareMainPageCode(file: GeneratedFile, componentNames: string[]): string {
  let code = stripTypeScript(file.content);

  // Replace react import
  code = code.replace(
    /import\s+.*?\s+from\s+['"]react['"];?\s*/g,
    "const { useState, useEffect, useCallback, useMemo, useRef, useContext, createContext, Fragment } = React;\n"
  );

  // Replace Next.js imports with no-ops or mocks
  code = code.replace(/import\s+.*?\s+from\s+['"]next\/[^'"]+['"];?\s*/g, "");

  // Replace lucide-react with placeholder spans
  code = code.replace(/import\s+.*?\s+from\s+['"]lucide-react['"];?\s*/g, "");

  // Replace react-dom imports
  code = code.replace(/import\s+.*?\s+from\s+['"]react-dom[^'"]*['"];?\s*/g, "");

  // Replace component imports with window.__components references
  code = code.replace(
    /import\s+(\w+)\s+from\s+['"][^'"]+['"];?\s*/g,
    (_, name) => {
      return `const ${name} = window.__components?.["${name}"] || ((props) => React.createElement('div', {className:'p-2 border border-dashed border-gray-300 rounded text-gray-400 text-sm'}, '${name}'));\n`;
    }
  );

  // Map named imports { Foo, Bar } to window.__components references
  code = code.replace(
    /import\s+\{([^}]+)\}\s+from\s+['"][^'"]+['"];?\s*/g,
    (_, names) => {
      return names
        .split(",")
        .map((n: string) => n.trim())
        .filter((n: string) => n && !n.startsWith("type "))
        .map(
          (n: string) =>
            `const ${n} = window.__components?.["${n}"] || ((props) => React.createElement('div', {className:'p-2 border border-dashed border-gray-300 rounded text-gray-400 text-sm'}, '${n}'));\n`
        )
        .join("");
    }
  );
  code = code.replace(/import\s+['"][^'"]+['"];?\s*/g, "");

  // Capture default export for rendering
  code = code
    .replace(
      /export\s+default\s+function\s+(\w+)\s*\(/g,
      "window.__PreviewComponent = function $1("
    )
    .replace(/export\s+default\s+(\w+)\s*;?/g, "window.__PreviewComponent = $1;");

  // Remove other export keywords
  code = code.replace(/export\s+(?!default)/g, "");

  return code;
}

/**
 * Escape a JS string for embedding inside a template literal in an HTML script block.
 */
function escapeForScriptEmbed(code: string): string {
  return code
    .replace(/\\/g, "\\\\")
    .replace(/`/g, "\\`")
    .replace(/\$/g, "\\$")
    .replace(/<\/script>/gi, "<\\/script>");
}

/* ------------------------------------------------------------------ */
/*  buildPreviewHtml — the main export                                 */
/* ------------------------------------------------------------------ */

/**
 * Build a complete HTML document that renders the generated Next.js project
 * inside a sandboxed iframe.  Bundles ALL component files so child components
 * referenced by the main page are available at render time.
 */
export function buildPreviewHtml(files: GeneratedFile[]): string {
  // Safety-net: unescape any JSON-encoded file content
  const cleanFiles = files.map((f) => ({
    ...f,
    content: unescapeFileContent(f.content),
  }));

  const mainFile = findMainPage(cleanFiles);
  if (!mainFile) {
    return '<!DOCTYPE html><html><body style="display:flex;align-items:center;justify-content:center;min-height:100vh;font-family:sans-serif;color:#666"><p>No page component found in the generated project.</p></body></html>';
  }

  const mainPath = mainFile.path.replace(/\\/g, "/");

  // Collect component files (everything except main page, layout, configs)
  const componentFiles = cleanFiles.filter((f) => isComponentFile(f, mainPath));

  // Prepare component code blocks
  const preparedComponents: { name: string; jsCode: string }[] = [];
  for (const cf of componentFiles) {
    try {
      preparedComponents.push(prepareComponentCode(cf));
    } catch {
      // Skip broken component files
    }
  }

  // Build component registration code
  const componentNames = preparedComponents.map((c) => c.name);
  const componentCodeBlocks = preparedComponents
    .map((c) => `// --- Component: ${c.name} ---\n${c.jsCode}`)
    .join("\n\n");

  // Prepare main page code
  const mainPageCode = prepareMainPageCode(mainFile, componentNames);

  const allCode = `
// Initialize component registry
window.__components = window.__components || {};

// ===== COMPONENTS =====
${componentCodeBlocks}

// ===== MAIN PAGE =====
${mainPageCode}
`;

  const escaped = escapeForScriptEmbed(allCode);

  // Extract globals.css custom styles if present
  const globalsCss = cleanFiles.find((f) =>
    f.path.replace(/\\/g, "/").endsWith("globals.css")
  );
  let customStyles = "";
  if (globalsCss) {
    // Extract custom CSS rules (skip @tailwind directives)
    customStyles = globalsCss.content
      .replace(/@tailwind\s+\w+\s*;/g, "")
      .replace(/@import\s+[^;]+;/g, "")
      .trim();
  }

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <script crossorigin="anonymous" src="https://cdn.tailwindcss.com"></script>
  <script crossorigin="anonymous" src="https://cdn.jsdelivr.net/npm/react@18.3.1/umd/react.production.min.js"></script>
  <script crossorigin="anonymous" src="https://cdn.jsdelivr.net/npm/react-dom@18.3.1/umd/react-dom.production.min.js"></script>
  <script crossorigin="anonymous" src="https://cdn.jsdelivr.net/npm/@babel/standalone@7.26.4/babel.min.js"></script>
  <style>
    body { font-family: 'Inter', system-ui, -apple-system, sans-serif; }
    ${customStyles}
  </style>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
</head>
<body class="min-h-screen bg-white">
  <div id="root"></div>
  <div id="preview-fallback" style="display:flex;align-items:center;justify-content:center;min-height:100vh;font-family:sans-serif">
    <div style="text-align:center;color:#666">
      <div style="margin-bottom:12px;font-size:14px">Loading preview...</div>
    </div>
  </div>
  <script>
    window.__previewRendered = false;
    window.onerror = function(msg) {
      if (window.__previewRendered) return;
      var fb = document.getElementById('preview-fallback');
      if (fb) {
        fb.innerHTML = '<div style="padding:1.5rem;font-family:monospace;max-width:600px">'
          + '<h3 style="color:#ef4444;margin-bottom:0.5rem">Preview Error</h3>'
          + '<pre style="color:#666;font-size:12px;white-space:pre-wrap;word-break:break-all">' + (msg || 'Unknown error') + '</pre>'
          + '<p style="color:#999;font-size:11px;margin-top:0.5rem">Download and run the code locally for full functionality.</p>'
          + '</div>';
      }
    };
    setTimeout(function() {
      if (!window.__previewRendered) {
        var fb = document.getElementById('preview-fallback');
        if (fb && fb.textContent.indexOf('Loading') !== -1) {
          fb.innerHTML = '<div style="padding:1.5rem;font-family:sans-serif;text-align:center;max-width:400px">'
            + '<p style="color:#666;font-size:14px;margin-bottom:8px">Preview could not load</p>'
            + '<p style="color:#999;font-size:12px">CDN scripts or Babel transpilation may have failed. Download and run the code locally.</p>'
            + '</div>';
        }
      }
    }, 8000);
  </script>
  <script id="__preview_jsx" type="text/plain">
      ${escaped}

      var App = window.__PreviewComponent || (function() { return React.createElement('div', {
        style: { display:'flex', alignItems:'center', justifyContent:'center', minHeight:'100vh', color:'#999', fontFamily:'sans-serif' }
      }, 'No default export found'); });

      var root = document.getElementById('root');
      if (root) {
        var fb = document.getElementById('preview-fallback');
        if (fb) fb.style.display = 'none';
        window.__previewRendered = true;
        ReactDOM.createRoot(root).render(React.createElement(App));
      }
  </script>
  <script>
    try {
      var jsxCode = document.getElementById('__preview_jsx').textContent;
      var transpiled = Babel.transform(jsxCode, { presets: ['react'] }).code;
      new Function(transpiled)();
    } catch (e) {
      var fb = document.getElementById('preview-fallback');
      if (fb) {
        fb.innerHTML = '<div style="padding:1.5rem;font-family:monospace;max-width:600px">'
          + '<h3 style="color:#ef4444;margin-bottom:0.5rem">Preview Error</h3>'
          + '<pre style="color:#666;font-size:12px;white-space:pre-wrap;word-break:break-all">' + (e.message || String(e)) + '</pre>'
          + '<p style="color:#999;font-size:11px;margin-top:0.5rem">Download and run the code locally for full functionality.</p>'
          + '</div>';
      }
    }
  </script>
</body>
</html>`;
}
