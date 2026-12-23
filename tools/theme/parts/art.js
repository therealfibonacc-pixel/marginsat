/* One drawing system: every tool is 250 long and 56 thick, held at the same angle, its tip on the same line,
   lit from the top in three bands (light 0-14, base 14-42, shade 42-56). */
const tool = (body, mark) => '<svg class="tool" viewBox="0 0 280 216" aria-hidden="true">' + mark + '<g transform="translate(48 178) rotate(-36) translate(0 -28)">' + body + "</g></svg>";
const bands = (x, w, l, b, s) => '<path d="M' + x + " 0h" + w + "v14h-" + w + 'z" fill="' + l + '"/><path d="M' + x + " 13.500h" + w + "v29h-" + w + 'z" fill="' + b + '"/><path d="M' + x + " 42h" + w + "v14h-" + w + 'z" fill="' + s + '"/>';
const PENCIL = '<path d="M0 28L54 0H70V56H54z" fill="#f7dfb8"/><path d="M0 28L54 56H70V42H27z" fill="#e6c594"/><path d="M0 28L17 19.2Q14 28 17 36.8z" fill="#23252e"/>' +
  '<path d="M66 0H192V14H66Q54 7 66 0z" fill="#ffdc6b"/><path d="M66 13.500H192V42.500H66Q48 28 66 13.500z" fill="#ffc21f"/><path d="M66 42H192V56H66Q54 49 66 42z" fill="#e59f00"/>' +
  bands(192, 24, "#eef1f6", "#c9cfdb", "#9aa2b3") + '<path d="M199 0v56M209 0v56" stroke="#8a93a6" stroke-width="2.5"/><path d="M216 0H236Q250 0 250 14H216z" fill="#ffc3cf"/><path d="M216 13.500H250V42.500H216z" fill="#ff9db0"/><path d="M216 42H250Q250 56 236 56H216z" fill="#ea7d94"/>';
const ERASER = '<path d="M14 0H96V14H0Q0 0 14 0z" fill="#ffd0da"/><path d="M0 13.500H96V42.500H0z" fill="#ffb0c0"/><path d="M0 42H96V56H6Q0 56 0 48z" fill="#f08ea4"/>' +
  bands(84, 152, "#ffffff", "#f1f3f8", "#d3d9e5") + '<path d="M104 0H128V14H104z" fill="#4d74f5"/><path d="M104 13.500H128V42.500H104z" fill="#2347d9"/><path d="M104 42H128V56H104z" fill="#1834a6"/><path d="M192 0H216V14H192z" fill="#4d74f5"/><path d="M192 13.500H216V42.500H192z" fill="#2347d9"/><path d="M192 42H216V56H192z" fill="#1834a6"/>' +
  '<path d="M236 0H240Q250 0 250 10V14H236z" fill="#ffd0da"/><path d="M236 13.500H250V42.500H236z" fill="#ffb0c0"/><path d="M236 42H250V46Q250 56 240 56H236z" fill="#f08ea4"/>';
const MARKER = '<path d="M0 37L22 16H34V41H5z" fill="#b2dc00"/><path d="M0 37L22 16H34V24H19L4 39z" fill="#dcff52"/>' +
  '<path d="M32 13L66 0V56L32 43z" fill="#2c313d"/><path d="M32 13L66 0V14L32 21z" fill="#4a5160"/><path d="M32 36L66 42V56L32 43z" fill="#191c25"/>' +
  bands(65, 14, "#4a5160", "#2c313d", "#191c25") + bands(78, 135, "#ecff9a", "#d0f53a", "#a5cc12") +
  '<path d="M212 0H236Q250 0 250 14H212z" fill="#4a5160"/><path d="M212 13.500H250V42.500H212z" fill="#2c313d"/><path d="M212 42H250Q250 56 236 56H212z" fill="#191c25"/><path d="M118 21H186V35H118z" fill="#fff" opacity=".9"/>';
const PAPER = '<path d="M8 140H272V216H8z" fill="#fff"/>';   // the pencil leaves graphite, the eraser lifts it, the highlighter marks print
const ART = {
  practice:tool(PENCIL, PAPER + '<path d="M50 178C66 152 84 204 102 178S138 154 154 178 190 202 206 178 232 166 248 176" fill="none" stroke="#23252e" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'),
  review:tool(ERASER, PAPER + '<path d="M22 178C34 160 46 196 58 178S82 160 96 178 120 194 132 178" fill="none" stroke="#e3e4ea" stroke-width="5" stroke-linecap="round"/><path d="M134 178C146 160 158 196 172 178S198 160 212 178 236 192 252 176" fill="none" stroke="#23252e" stroke-width="5" stroke-linecap="round"/><g fill="#f08ea4"><circle cx="24" cy="196" r="3.500"/><circle cx="37" cy="203" r="2.500"/><circle cx="100" cy="200" r="3.500"/><circle cx="116" cy="194" r="2.500"/></g>'),
  learn:tool(MARKER, PAPER + '<path d="M46 163H216V191H46z" fill="#d0f53a"/><path d="M28 177H252" stroke="#23252e" stroke-width="5" stroke-linecap="round" stroke-dasharray="38 13 24 13 46 13"/><path d="M28 203H190" stroke="#c4c6d0" stroke-width="5" stroke-linecap="round" stroke-dasharray="30 13 44 13"/>')
};
