import { defineConfig } from 'astro/config';

const siteUrl = process.env.SITE_URL || 'https://cookbook.pmtlab.cn';
const basePath = process.env.SITE_BASE || '/';

export default defineConfig({
  site: siteUrl,
  base: basePath,
  output: 'static',
  trailingSlash: 'always',
  build: {
    format: 'directory',
  },
});
