// reads JSON array of latex strings on stdin, prints JSON array of Margin-style KaTeX HTML
const katex = require('katex');
const PFX = new Set(['accent','base','fix','hdashline','hline','inner','newline','overlay','overline','root','rule','sizing','smash','sout','stretchy','strut','tag','thinbox','underline','vbox']);
let buf=''; process.stdin.on('data',d=>buf+=d).on('end',()=>{
  const out = JSON.parse(buf).map(s => {
    let h = katex.renderToString(s, {output:'html', throwOnError:true});
    return h.replace(/class="([^"]*)"/g, (m, c) => 'class="' + c.split(' ').map(t => PFX.has(t) ? 'katex-' + t : t).join(' ') + '"');
  });
  process.stdout.write(JSON.stringify(out));
});
