// node render.js <spec.json> <outdir>
const fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const [spec,out]=process.argv.slice(2);const S=JSON.parse(fs.readFileSync(spec));
const A=path.resolve(__dirname,'../assets');
const font=n=>'data:font/woff2;base64,'+fs.readFileSync(path.join(A,n)).toString('base64');
const obl='data:image/jpeg;base64,'+fs.readFileSync(path.join(A,'obl.jpg')).toString('base64');
const rose='data:image/png;base64,'+fs.readFileSync(path.join(A,'rose.png')).toString('base64');
const css=`@font-face{font-family:T;font-weight:500;src:url(${font('tiktok-sans-latin-500-normal.woff2')})}
@font-face{font-family:T;font-weight:700;src:url(${font('tiktok-sans-latin-700-normal.woff2')})}
html,body{margin:0;width:1080px;height:1920px;background:transparent}
.b{position:absolute;left:40px;right:40px;text-align:center;color:#fff;font-family:T}
.sub{top:1305px;transform:translateY(-50%);font-weight:500;font-size:54px;letter-spacing:-0.5px;
 text-shadow:-2px -2px 0 #000,2px -2px 0 #000,-2px 2px 0 #000,2px 2px 0 #000,0 0 6px rgba(0,0,0,.6)}
.top{top:285px;transform:translateY(-50%);font-weight:700;font-size:66px;line-height:1.12;letter-spacing:-1px;
 text-shadow:0 2px 8px rgba(0,0,0,.55),0 0 2px rgba(0,0,0,.6)}
.top img{height:62px;vertical-align:-8px;margin-left:6px}
.top img.p{height:240px;vertical-align:-98px;border-radius:10px;margin:0 6px;box-shadow:0 2px 8px rgba(0,0,0,.5)}
.sub img.p{height:190px;vertical-align:-75px;border-radius:8px;margin-left:8px;box-shadow:0 2px 6px rgba(0,0,0,.6)}`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const it of S){it.text=it.text.replace('{obl}',`<img class="p" src="${obl}">`);const html=it.kind==='top'?`<div class="b top">${it.text}<img src="${rose}"></div>`:`<div class="b sub">${it.text}</div>`;
await p.setContent(`<html><head><style>${css}</style></head><body>${html}</body></html>`);await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:path.join(out,it.file),omitBackground:true});}
await b.close();})();
