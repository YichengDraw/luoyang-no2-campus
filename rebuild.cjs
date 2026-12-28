// Rebuild the single-file application from its JS, CSS, HTML and baked data.
// All scripts run locally. No npm command, browser or graphics context is used.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
process.chdir(__dirname);
function check(ok, message) {
    if (!ok) throw new Error(message);
}
const manifest = JSON.parse(fs.readFileSync('manifest.json', 'utf8'));
const env = process.env;
const folder = path.resolve(env.PROD || 'dist');
const output = path.resolve(process.argv[2] || 'delivery/自由漫游.html');
const platform = process.platform + '-' + process.arch;
const esbin = path.resolve('node_modules', '@esbuild', platform, process.platform === 'win32' ? 'esbuild.exe' : 'bin/esbuild');
check(fs.existsSync(esbin), '找不到当前平台的 esbuild。请在工程根目录执行 npm ci。');
if (process.platform !== 'win32' && !(fs.statSync(esbin).mode & 0o111)) fs.chmodSync(esbin, 0o755);
env.ESBUILD_BINARY_PATH = esbin;
const modules = path.resolve('node_modules') + path.sep;
for (const dep of ['esbuild','three','fflate','@dimforge/rapier3d-compat']) {
    check(require.resolve(dep).startsWith(modules), '缺少工程内依赖 ' + dep);
}
for (const opt of ['DEV','DEBUG','NO_LUX','COVER','SHELLHTML','LUX_OUT','ENTRY']) delete env[opt];
env.HTML = output;
env.PROD = folder;
const scene = fs.statSync(path.join(folder, 'scene.gz'));
// Some unzip tools reset timestamps. The production packer uses the mtime to
// check that lighting was baked for this scene. Repair only the archived data.
for (const name of ['daylight.gz', 'indirect.gz']) {
    const file = path.join(folder, name);
    const stat = fs.statSync(file);
    if (stat.mtimeMs < scene.mtimeMs) {
        check(folder === path.resolve('dist') && scene.size === manifest.sizes['dist/scene.gz'] &&
            stat.size === manifest.sizes['dist/' + name], '请为新模型重新计算照明文件 ' + name);
        fs.utimesSync(file, stat.atime, new Date(scene.mtimeMs + 2000));
    }
}
require('./src/client/pack.cjs');
const raw = fs.readFileSync(output, 'utf8');
const ids = new Set();
const blocks = /<script type="application\/octet-stream" id="asset-([^"]+)">([A-Za-z0-9+\/=]+)<\/script>/g;
for (const [,name,data] of raw.matchAll(blocks)) {
    const source = path.join(manifest.baked.includes(name) ? folder : 'web/assets', name);
    check(!ids.has(name) && Buffer.byteLength(data, 'base64') === fs.statSync(source).size, '内嵌文件不完整 ' + name);
    ids.add(name);
}
for (const name of [...manifest.baked, ...manifest.web]) check(ids.has(name), '缺少内嵌文件 ' + name);
const views = JSON.parse(raw.match(/<script id="views" type="application\/json">([\s\S]*?)<\/script>/)[1]);
check(views.length && new Set(views.map(v => v.id)).size === views.length, '视点为空或重复');
check(!/<script[^>]*\bsrc=|<link[^>]*\brel=["']stylesheet/i.test(raw), '生成文件引用了外置脚本或样式');
check(!/<!--(?:GAME|VIEWS|ASSETS|MAPSVG|COVER)-->|\/\*THEME\*\//.test(raw), '页面仍含模板占位符');
const start = raw.indexOf('<script>', raw.indexOf('</script>', raw.indexOf('id="views"')));
const end = raw.indexOf('</script>', start);
check(start >= 0 && end > start + 500000, '缺少应用脚本');
new vm.Script(raw.slice(start+8,end), { filename: 'campus.bundle.js' });
console.log('完成 ' + views.length + ' 个视点，' + ids.size + ' 个内嵌资源文件，JavaScript 语法通过。');
console.log(path.relative(__dirname,output) || output);
