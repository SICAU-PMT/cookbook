import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import yaml from 'js-yaml';
import { Marked } from 'marked';
import katex from 'katex';
import { createHighlighter, type Highlighter } from 'shiki';

export const CATEGORIES = [
  'Agent Patterns',
  'Tools',
  'RAG & Retrieval',
  'Prompt Engineering',
  'Evals',
  'Multimodal',
  'Fine-Tuning',
  'Observability',
  'Responses',
  'Skills',
  'Thinking',
  'Integrations',
  'Cybersecurity',
  'Workflows & SDK',
  'Research Notes',
] as const;

export type CategoryName = (typeof CATEGORIES)[number];

export interface CategoryMeta {
  labelZh: string;
  hue: number;
  tone: 'blue' | 'orange' | 'green' | 'red' | 'violet';
  icon: 'terminal' | 'wrench' | 'search' | 'sparkles' | 'check' | 'eye' | 'sliders' | 'activity' | 'layers' | 'book';
}

export const CATEGORY_META: Record<CategoryName, CategoryMeta> = {
  'Agent Patterns': { labelZh: '智能体模式', hue: 215, tone: 'blue', icon: 'terminal' },
  Tools: { labelZh: '工具', hue: 26, tone: 'orange', icon: 'wrench' },
  'RAG & Retrieval': { labelZh: 'RAG 与检索', hue: 145, tone: 'green', icon: 'search' },
  'Prompt Engineering': { labelZh: '提示工程', hue: 262, tone: 'violet', icon: 'sparkles' },
  Evals: { labelZh: '评测', hue: 28, tone: 'orange', icon: 'check' },
  Multimodal: { labelZh: '多模态', hue: 356, tone: 'red', icon: 'eye' },
  'Fine-Tuning': { labelZh: '微调', hue: 22, tone: 'orange', icon: 'sliders' },
  Observability: { labelZh: '可观测性', hue: 145, tone: 'green', icon: 'activity' },
  Responses: { labelZh: '响应', hue: 215, tone: 'blue', icon: 'sparkles' },
  Skills: { labelZh: 'Skills', hue: 152, tone: 'green', icon: 'layers' },
  Thinking: { labelZh: '思考', hue: 262, tone: 'violet', icon: 'sparkles' },
  Integrations: { labelZh: '集成', hue: 262, tone: 'violet', icon: 'layers' },
  Cybersecurity: { labelZh: '安全', hue: 356, tone: 'red', icon: 'check' },
  'Workflows & SDK': { labelZh: '工作流与 SDK', hue: 215, tone: 'blue', icon: 'layers' },
  'Research Notes': { labelZh: '研究笔记', hue: 28, tone: 'orange', icon: 'book' },
};

export interface AuthorProfile {
  username: string;
  name: string;
  website: string;
  avatar: string;
  affiliation?: string;
}

export interface RawRegistryEntry {
  title: string;
  description: string;
  path: string;
  slug?: string;
  categories: CategoryName[];
  github_url?: string;
  authors: string[];
  date: string;
  featured?: boolean;
  tags?: string[];
  difficulty?: 'beginner' | 'intermediate' | 'advanced' | '';
  archived?: boolean;
}

export interface CookbookEntry {
  title: string;
  description: string;
  path: string;
  slug: string;
  categories: CategoryName[];
  githubUrl: string;
  authors: AuthorProfile[];
  date: string;
  dateFormatted: string;
  featured: boolean;
  tags: string[];
  difficulty?: string;
}

export interface TocHeading {
  depth: 2 | 3;
  text: string;
  id: string;
}

export interface NotebookOutputBlock {
  kind: 'text' | 'html' | 'image' | 'error';
  content: string;
  mime?: string;
}

export interface RenderedCell {
  index: number;
  cellType: 'markdown' | 'code' | 'raw';
  executionCount: number | null;
  html: string;
  rawCode?: string;
  outputs: NotebookOutputBlock[];
}

export interface RenderedNotebook {
  cells: RenderedCell[];
  toc: TocHeading[];
  codeCellCount: number;
}

const GITHUB_REPO_URL = 'https://github.com/SICAU-PMT/cookbook';

export function resolveRepoRoot(): string {
  const candidates = [
    path.resolve(process.cwd(), '..'),
    process.cwd(),
    path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..'),
  ];
  for (const candidate of candidates) {
    if (fs.existsSync(path.join(candidate, 'registry.yaml'))) {
      return candidate;
    }
  }
  return candidates[0];
}

export function deriveSlug(entry: Pick<RawRegistryEntry, 'path' | 'slug'>): string {
  if (entry.slug) return entry.slug;
  return entry.path
    .replace(/\.ipynb$/i, '')
    .replace(/[/_]+/g, '-')
    .toLowerCase()
    .replace(/[^a-z0-9-]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

export function formatDateZh(dateStr: string): string {
  const parts = dateStr.split('-');
  if (parts.length !== 3) return dateStr;
  const [y, m] = parts;
  return `${y} 年 ${Number(m)} 月`;
}

export function loadAuthors(repoRoot = resolveRepoRoot()): Record<string, AuthorProfile> {
  const authorsPath = path.join(repoRoot, 'authors.yaml');
  if (!fs.existsSync(authorsPath)) return {};
  const raw = fs.readFileSync(authorsPath, 'utf-8');
  const parsed = yaml.load(raw) as Record<string, Record<string, string>> | null;
  if (!parsed || typeof parsed !== 'object') return {};

  const result: Record<string, AuthorProfile> = {};
  for (const [username, info] of Object.entries(parsed)) {
    result[username] = {
      username,
      name: info?.name || username,
      website: info?.website || `https://github.com/${username}`,
      avatar: info?.avatar || `https://github.com/${username}.png`,
      affiliation: info?.affiliation,
    };
  }
  return result;
}

export function loadCookbooks(repoRoot = resolveRepoRoot()): CookbookEntry[] {
  const registryPath = path.join(repoRoot, 'registry.yaml');
  if (!fs.existsSync(registryPath)) return [];
  const raw = fs.readFileSync(registryPath, 'utf-8');
  const parsed = yaml.load(raw) as RawRegistryEntry[] | null;
  if (!Array.isArray(parsed)) return [];

  const authorsMap = loadAuthors(repoRoot);

  return parsed
    .filter((item) => !item.archived)
    .map((item) => {
      const slug = deriveSlug(item);
      const resolvedAuthors = (item.authors || []).map(
        (username) =>
          authorsMap[username] || {
            username,
            name: username,
            website: `https://github.com/${username}`,
            avatar: `https://github.com/${username}.png`,
          },
      );
      return {
        title: item.title,
        description: item.description,
        path: item.path,
        slug,
        categories: item.categories || [],
        githubUrl: item.github_url || `${GITHUB_REPO_URL}/blob/main/${item.path}`,
        authors: resolvedAuthors,
        date: item.date,
        dateFormatted: formatDateZh(item.date),
        featured: Boolean(item.featured),
        tags: item.tags || [],
        difficulty: item.difficulty || undefined,
      };
    })
    .sort((a, b) => b.date.localeCompare(a.date));
}

export function getFeaturedCookbooks(cookbooks: CookbookEntry[], limit = 6): CookbookEntry[] {
  if (cookbooks.length === 0) return [];
  const explicitlyFeatured = cookbooks.filter((c) => c.featured);
  if (explicitlyFeatured.length > 0) {
    return explicitlyFeatured.slice(0, Math.max(limit, explicitlyFeatured.length));
  }
  return cookbooks.slice(0, limit);
}

let highlighterPromise: Promise<Highlighter> | null = null;

async function getHighlighter(): Promise<Highlighter> {
  if (!highlighterPromise) {
    highlighterPromise = createHighlighter({
      themes: ['github-light', 'github-dark'],
      langs: ['python', 'bash', 'shell', 'yaml', 'json', 'markdown', 'typescript', 'javascript', 'sql', 'diff', 'html', 'css', 'text'],
    });
  }
  return highlighterPromise;
}

function escapeHtml(text: string): string {
  return text
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

function stripAnsi(text: string): string {
  // eslint-disable-next-line no-control-regex
  return text.replace(/\u001b\[[0-9;]*[a-zA-Z]/g, '');
}

function slugifyHeading(text: string, seen: Map<string, number>): string {
  const plain = text.replace(/<[^>]+>/g, '').trim();
  const base =
    plain
      .toLowerCase()
      .replace(/[^\p{L}\p{N}\s-]/gu, '')
      .trim()
      .replace(/\s+/g, '-') || 'section';
  const count = seen.get(base) || 0;
  seen.set(base, count + 1);
  return count === 0 ? base : `${base}-${count}`;
}

function renderMathInMarkdown(
  source: string,
  renderKatex: (expr: string, displayMode: boolean) => string,
): { text: string; restore: (html: string) => string } {
  const tokens: string[] = [];
  const stash = (rendered: string) => {
    const idx = tokens.length;
    tokens.push(rendered);
    return `@@MATH_TOKEN_${idx}@@`;
  };

  const codeStash: string[] = [];
  let protectedText = source.replace(/```[\s\S]*?```|`[^`\n]+`/g, (match) => {
    const idx = codeStash.length;
    codeStash.push(match);
    return `@@CODE_TOKEN_${idx}@@`;
  });

  protectedText = protectedText.replace(/\$\$([\s\S]+?)\$\$/g, (_, expr: string) =>
    stash(`<div class="math-block">${renderKatex(expr.trim(), true)}</div>`),
  );

  protectedText = protectedText.replace(/(?<!\\)\$([^\n$]+?)\$/g, (_, expr: string) =>
    stash(renderKatex(expr.trim(), false)),
  );

  protectedText = protectedText.replace(/@@CODE_TOKEN_(\d+)@@/g, (_, idx: string) => codeStash[Number(idx)]);

  return {
    text: protectedText,
    restore: (html: string) => html.replace(/@@MATH_TOKEN_(\d+)@@/g, (_, idx: string) => tokens[Number(idx)]),
  };
}

function copyNotebookAssetIfLocal(
  rawUrl: string,
  notebookDir: string,
  slug: string,
  repoRoot: string,
): string {
  if (!rawUrl || /^(https?:|data:|#|\/)/i.test(rawUrl)) return rawUrl;
  const candidate = path.resolve(notebookDir, rawUrl);
  if (!candidate.startsWith(repoRoot) || !fs.existsSync(candidate) || !fs.statSync(candidate).isFile()) {
    return rawUrl;
  }
  const destDir = path.join(repoRoot, 'web', 'public', 'notebook-assets', slug);
  fs.mkdirSync(destDir, { recursive: true });
  const filename = path.basename(candidate);
  fs.copyFileSync(candidate, path.join(destDir, filename));
  const basePath = (process.env.SITE_BASE || '/').replace(/\/?$/, '/');
  return `${basePath}notebook-assets/${slug}/${filename}`;
}

export async function renderNotebook(
  cookbook: CookbookEntry,
  repoRoot = resolveRepoRoot(),
): Promise<RenderedNotebook> {
  const nbPath = path.join(repoRoot, cookbook.path);
  const notebookDir = path.dirname(nbPath);
  const rawJson = JSON.parse(fs.readFileSync(nbPath, 'utf-8')) as {
    cells?: Array<{
      cell_type: 'markdown' | 'code' | 'raw';
      execution_count?: number | null;
      source?: string[] | string;
      attachments?: Record<string, Record<string, string>>;
      outputs?: Array<Record<string, unknown>>;
    }>;
  };

  const highlighter = await getHighlighter();
  const loadedLangs = new Set(highlighter.getLoadedLanguages());
  const toc: TocHeading[] = [];
  const headingSeen = new Map<string, number>();
  let codeCellCount = 0;

  const renderKatex = (expr: string, displayMode: boolean) => {
    try {
      return katex.renderToString(expr, { displayMode, throwOnError: false });
    } catch {
      return `<code>${escapeHtml(expr)}</code>`;
    }
  };

  const cells: RenderedCell[] = [];
  for (const [index, cell] of (rawJson.cells || []).entries()) {
    const rawSource = Array.isArray(cell.source) ? cell.source.join('') : String(cell.source || '');

    if (cell.cell_type === 'markdown') {
      let withAttachments = rawSource;
      if (cell.attachments) {
        for (const [name, mimes] of Object.entries(cell.attachments)) {
          const entry = Object.entries(mimes)[0];
          if (entry) {
            const [mime, b64] = entry;
            withAttachments = withAttachments.replaceAll(
              `attachment:${name}`,
              `data:${mime};base64,${b64}`,
            );
          }
        }
      }

      const { text: mathProtected, restore } = renderMathInMarkdown(withAttachments, renderKatex);

      const markedInstance = new Marked({
        gfm: true,
        breaks: false,
        renderer: {
          heading({ tokens, depth }) {
            let inner = this.parser.parseInline(tokens);
            let customId: string | null = null;
            const customMatch = inner.match(/\s*\{#([a-zA-Z0-9_-]+)\}\s*$/);
            if (customMatch) {
              customId = customMatch[1];
              inner = inner.slice(0, customMatch.index).trim();
            }
            const id = customId || slugifyHeading(inner, headingSeen);
            if (depth === 2 || depth === 3) {
              toc.push({ depth, text: inner.replace(/<[^>]+>/g, '').trim(), id });
            }
            return `<h${depth} id="${id}" class="nb-h${depth}">${inner}</h${depth}>\n`;
          },
          code({ text, lang }) {
            const normalized = (lang || 'text').toLowerCase();
            const safeLang = loadedLangs.has(normalized) ? normalized : 'text';
            const highlighted = highlighter.codeToHtml(text, {
              lang: safeLang,
              themes: { light: 'github-light', dark: 'github-dark' },
              defaultColor: false,
            });
            return `<div class="code-box"><button type="button" class="copy-float-btn" data-copy-code="${escapeHtml(text)}" aria-label="复制代码" title="复制代码"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></button><div class="code-scroll">${highlighted}</div></div>\n`;
          },
          image({ href, title, text }) {
            const resolvedHref = copyNotebookAssetIfLocal(href, notebookDir, cookbook.slug, repoRoot);
            const titleAttr = title ? ` title="${escapeHtml(title)}"` : '';
            return `<figure class="nb-figure"><img src="${escapeHtml(resolvedHref)}" alt="${escapeHtml(text || '')}"${titleAttr} />${text ? `<figcaption>${escapeHtml(text)}</figcaption>` : ''}</figure>`;
          },
        },
      });

      const renderedHtml = restore(await markedInstance.parse(mathProtected));
      cells.push({
        index,
        cellType: 'markdown',
        executionCount: null,
        html: renderedHtml,
        outputs: [],
      });
    } else if (cell.cell_type === 'code') {
      codeCellCount += 1;
      const highlighted = highlighter.codeToHtml(rawSource, {
        lang: 'python',
        themes: { light: 'github-light', dark: 'github-dark' },
        defaultColor: false,
      });

      const outputs: NotebookOutputBlock[] = [];
      for (const out of cell.outputs || []) {
        const outType = String(out.output_type || '');
        if (outType === 'stream') {
          const textArr = out.text as string[] | string | undefined;
          const text = Array.isArray(textArr) ? textArr.join('') : String(textArr || '');
          outputs.push({ kind: 'text', content: stripAnsi(text) });
        } else if (outType === 'execute_result' || outType === 'display_data') {
          const data = (out.data || {}) as Record<string, string[] | string>;
          if (data['image/png']) {
            const b64 = Array.isArray(data['image/png']) ? data['image/png'].join('') : data['image/png'];
            outputs.push({ kind: 'image', content: `data:image/png;base64,${b64.trim()}`, mime: 'image/png' });
          } else if (data['image/jpeg']) {
            const b64 = Array.isArray(data['image/jpeg']) ? data['image/jpeg'].join('') : data['image/jpeg'];
            outputs.push({ kind: 'image', content: `data:image/jpeg;base64,${b64.trim()}`, mime: 'image/jpeg' });
          } else if (data['image/svg+xml']) {
            const svg = Array.isArray(data['image/svg+xml'])
              ? data['image/svg+xml'].join('')
              : data['image/svg+xml'];
            outputs.push({ kind: 'html', content: svg });
          } else if (data['text/html']) {
            const htmlOut = Array.isArray(data['text/html']) ? data['text/html'].join('') : data['text/html'];
            outputs.push({ kind: 'html', content: htmlOut });
          } else if (data['text/plain']) {
            const plain = Array.isArray(data['text/plain']) ? data['text/plain'].join('') : data['text/plain'];
            outputs.push({ kind: 'text', content: stripAnsi(plain) });
          }
        } else if (outType === 'error') {
          const traceback = (out.traceback as string[] | undefined) || [];
          const errText = traceback.length
            ? stripAnsi(traceback.join('\n'))
            : `${String(out.ename || 'Error')}: ${String(out.evalue || '')}`;
          outputs.push({ kind: 'error', content: errText });
        }
      }

      cells.push({
        index,
        cellType: 'code',
        executionCount: cell.execution_count ?? null,
        html: highlighted,
        rawCode: rawSource,
        outputs,
      });
    } else {
      cells.push({
        index,
        cellType: 'raw',
        executionCount: null,
        html: `<pre class="nb-raw-cell">${escapeHtml(rawSource)}</pre>`,
        outputs: [],
      });
    }
  }

  return { cells, toc, codeCellCount };
}
