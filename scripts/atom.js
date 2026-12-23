// hexo-generator-feed 4 removes line breaks, including those inside code blocks.
// Keep its IDs, metadata and ordering, and restore the rendered article HTML.
hexo.extend.filter.register('after_init', () => {
  const generate = hexo.extend.generator.get('atom');
  if (!generate) return;
  hexo.extend.generator.register('atom', async locals => {
    const feed = await generate.call(hexo, locals);
    if (!feed) return feed;
    const articles = new Map(locals.posts.map(post => [decodeURI(post.permalink), post]));
    feed.data = feed.data.replace(/<entry>[\s\S]*?<\/entry>/g, entry => {
      const id = entry.match(/<id>([^<]+)<\/id>/)[1];
      const post = articles.get(decodeURI(id));
      if (!post) throw new Error(`Unknown feed entry: ${id}`);
      const html = post.content
        .replace('<!-- bench -->', `<p><a href="${id}#play">打开交互实验，调整参数 →</a></p>`)
        .replace('<!-- rebench -->', `<p><a href="${id}#rebench">按编程语言对比 10 款模型的解决率和费用 →</a></p>`)
        .replace(/<!-- chart:(\w+) (.*?) -->/g, (_, key, title) =>
          `<p><a href="${id}#chart-${key}">查看图表：${title} →</a></p>`)
        .replace(/(href|src)="(\/(?!\/)|#)/g, (_, attr, prefix) =>
          `${attr}="${new URL(prefix, id).href}`)
        .replaceAll(']]>', ']]]]><![CDATA[>');
      return entry.replace(/<content>[\s\S]*?<\/content>/,
        () => `<content type="html"><![CDATA[${html}]]></content>`);
    });
    return feed;
  });
});
