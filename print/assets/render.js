/* Source renderer adapted from PDConSec/vsc-print.
 * Copyright 2019-2022 PD Consulting and Security.
 * See VSCodePrint-LICENSE.md. Only the editor/server integration is omitted.
 */
function fixMultilineSpans(text) {
    const classes = [];
    const spanRegex = /<(\/?)span(.*?)>/g;
    const tagAttrRegex = /(\S+)=["']?((?:.(?!["']?\s+(?:\S+)=|\s*\/?[>"']))+.)["']?/g;
    return text.split('\n').map(line => {
        const pre = classes.map(value => `<span class="${value}">`);
        let spanMatch;
        spanRegex.lastIndex = 0;
        while ((spanMatch = spanRegex.exec(line)) !== null) {
            if (spanMatch[1] !== '') {
                classes.pop();
                continue;
            }
            let attrMatch;
            tagAttrRegex.lastIndex = 0;
            while ((attrMatch = tagAttrRegex.exec(spanMatch[2])) !== null) {
                if (attrMatch[1].toLowerCase().trim() === 'class') classes.push(attrMatch[2]);
            }
        }
        return pre.join('') + line + '</span>'.repeat(classes.length);
    }).join('\n');
}

function renderCode(raw, extension) {
    if (raw.endsWith('\n')) raw = raw.slice(0, -1);
    let language = ['cc', 'cxx', 'h', 'hpp', 'hxx'].includes(extension) ? 'cpp' : extension;
    if (!hljs.getLanguage(language)) language = 'cpp';
    const rendered = fixMultilineSpans(hljs.highlight(raw, {language}).value);
    const lines = rendered.split('\n');
    const digits = String(lines.length).length;
    const rows = lines
        .map((line, i) => `<tr><td class="line-number">${i + 1}</td><td class="line-text">${line || '&nbsp;'}</td></tr>`)
        .join('\n');
    document.documentElement.style.setProperty('--ln-width', `${Math.max(digits, 2) + 0.8}ch`);
    document.body.innerHTML = `<table class="hljs">${rows}</table>`;
}
