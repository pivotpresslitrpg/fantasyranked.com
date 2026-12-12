// @ts-check
import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import sitemap, { ChangeFreqEnum } from '@astrojs/sitemap';

// Two archived articles link to the undated version of this guide.
/** @param {import('hast').Nodes} node */
function repairCultivationLink(node) {
  if (node.type === 'element' && node.tagName === 'a' &&
      node.properties.href === 'https://fantasyranked.com/blog/what-is-cultivation-fiction') {
    node.properties.href = '/blog/2026-05-25-what-is-xianxia-and-cultivation-fiction-a-complete-guide-for-new-readers/';
  }
  if ('children' in node) node.children.forEach(repairCultivationLink);
}

export default defineConfig({
  markdown: { rehypePlugins: [() => repairCultivationLink] },
  site: 'https://fantasyranked.com',
  trailingSlash: 'always',
  vite: {
    // Tailwind and Astro resolve distinct Vite declarations for the same plugin API.
    plugins: /** @type {NonNullable<import('astro').AstroUserConfig['vite']>['plugins']} */ ([tailwindcss()])
  },
  integrations: [
    sitemap({
      // /search/ is a noindex utility page; keep it out of the sitemap too.
      filter: (page) => !page.includes('/search/'),
      serialize(item) {
        const buildDate = new Date().toISOString();
        const dateMatch = item.url.match(/\/blog\/(\d{4}-\d{2}-\d{2})-/);

        if (item.url.includes('/for-professionals')) {
          // Evergreen hub: the durable ranking target for professional queries.
          item.priority = 0.95;
          item.changefreq = ChangeFreqEnum.MONTHLY;
          item.lastmod = buildDate;
        } else if (item.url.includes('/tags/')) {
          item.priority = 0.6;
          item.changefreq = ChangeFreqEnum.WEEKLY;
          item.lastmod = buildDate;
        } else if (item.url.includes('/editorial')) {
          item.priority = 0.5;
          item.changefreq = ChangeFreqEnum.YEARLY;
          item.lastmod = buildDate;
        } else if (item.url === 'https://fantasyranked.com/') {
          item.priority = 1.0;
          item.changefreq = ChangeFreqEnum.DAILY;
          item.lastmod = buildDate;
        } else if (item.url.includes('/rankings/')) {
          item.priority = 0.9;
          item.changefreq = ChangeFreqEnum.WEEKLY;
          item.lastmod = buildDate;
        } else if (item.url.includes('/blog/what-is-')) {
          item.priority = 0.95;
          item.changefreq = ChangeFreqEnum.MONTHLY;
          item.lastmod = dateMatch ? new Date(dateMatch[1]).toISOString() : buildDate;
        } else if (item.url.includes('/blog/')) {
          item.priority = 0.8;
          item.changefreq = ChangeFreqEnum.MONTHLY;
          item.lastmod = dateMatch ? new Date(dateMatch[1]).toISOString() : buildDate;
        } else if (item.url.includes('/new-releases')) {
          item.priority = 0.9;
          item.changefreq = ChangeFreqEnum.DAILY;
          item.lastmod = buildDate;
        } else {
          item.priority = 0.3;
          item.changefreq = ChangeFreqEnum.YEARLY;
          item.lastmod = buildDate;
        }
        return item;
      }
    })
  ]
});
