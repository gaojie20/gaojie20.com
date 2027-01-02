import { defineConfig } from 'astro/config';
import sitemap from './sitemap.mjs';
export default defineConfig({
  build:{format:'file'}, trailingSlash:'never', devToolbar:{enabled:false},
  integrations:[sitemap]
});
