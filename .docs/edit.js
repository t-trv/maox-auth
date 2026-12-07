/* Sửa docs ngay trên trang đã hiển thị. Chỉ dùng ở máy local (docs local cho phép PUT file .md). */
(function () {
  var td;
  var HOME = 'tong-quan/00-gioi-thieu';
  var DIRS = ['tong-quan', 'module', 'tich-hop'];
  /** Đường dẫn (tính từ gốc docs) đổi thành tương đối so với thư mục của file đang sửa, vì docs bật relativePath. */
  function rel(target) {
    var from = (file || '').split('/').slice(0, -1), to = target.split('/');
    // Ngoài docs (repo khác cùng thư mục maox, vd maox-clb/.docs/…): docsify cắt mất các ../ nên dựng lại: lên tới thư mục chứa các repo.
    if (DIRS.indexOf(to[0]) < 0) return new Array(from.length + 3).join('../') + target;
    while (from.length && to.length > 1 && from[0] === to[0]) { from.shift(); to.shift(); }
    return from.map(function () { return '..'; }).concat(to).join('/');
  }
  function service() {
    if (td) return td;
    td = new TurndownService({ headingStyle: 'atx', codeBlockStyle: 'fenced', bulletListMarker: '-', emDelimiter: '*', hr: '---' });
    td.use(turndownPluginGfm.gfm);
    td.escape = function (t) { return t.replace(/([\\`*|])/g, '\\$1'); };
    td.addRule('cell', {
      filter: ['th', 'td'],
      replacement: function (c, n) {
        var i = Array.prototype.indexOf.call(n.parentNode.childNodes, n);
        return (i === 0 ? '| ' : ' ') + c.replace(/(^|[^\\])\|/g, '$1\\|') + ' |';
      }
    });
    td.addRule('cellbr', { filter: function (n) { return n.nodeName === 'BR' && n.closest('td,th'); }, replacement: function () { return '<br>'; } });
    td.addRule('strike', { filter: ['del', 's', 'strike'], replacement: function (c) { return '~~' + c + '~~'; } });
    td.addRule('img', {
      filter: 'img',
      replacement: function (c, n) { return '![' + (n.getAttribute('alt') || '') + '](' + rel((n.getAttribute('src') || '').replace(/^\//, '')) + ')'; }
    });
    td.addRule('anchor', { filter: function (n) { return n.nodeName === 'A' && n.classList.contains('anchor'); }, replacement: function (c) { return c; } });
    td.addRule('doclink', {
      filter: function (n) { return n.nodeName === 'A' && !n.classList.contains('anchor') && /^#\//.test(n.getAttribute('href') || ''); },
      replacement: function (c, n) {
        var m = n.getAttribute('href').match(/^#\/([^?]*)(?:\?id=(.*))?$/);
        var path = m && (m[1] === '' || m[1] === 'README') ? HOME : m && decodeURIComponent(m[1]).replace(/^\//, '');
        var href = m ? rel(path + '.md') + (m[2] ? '#' + decodeURIComponent(m[2]) : '') : n.getAttribute('href');
        return '[' + c + '](' + href + ')';
      }
    });
    td.addRule('pre', {
      filter: function (n) { return n.nodeName === 'PRE' && n.querySelector('code'); },
      replacement: function (c, n) {
        var code = n.querySelector('code');
        var lang = (n.getAttribute('data-lang') || (code.className.match(/lang(?:uage)?-(\w+)/) || [])[1] || '');
        return '\n\n```' + lang + '\n' + code.textContent.replace(/\n$/, '') + '\n```\n\n';
      }
    });
    return td;
  }
  function toMarkdown(section) {
    var c = section.cloneNode(true);
    c.removeAttribute('contenteditable');
    return service().turndown(c).trim() + '\n';
  }
  async function put(url, body) { return fetch(url, { method: 'PUT', body: body }); }

  var file, original, bar;
  function bar_(html) {
    if (bar) bar.remove();
    bar = document.createElement('div');
    bar.id = 'edit-bar';
    bar.innerHTML = html;
    document.body.appendChild(bar);
    return bar;
  }
  function start() {
    var sec = document.querySelector('.markdown-section');
    fetch('/' + file, { cache: 'no-store' }).then(function (r) { return r.text(); }).then(function (t) { original = t; });
    sec.contentEditable = 'true';
    sec.classList.add('editing');
    document.getElementById('edit-btn').hidden = true;
    var b = bar_('<span>Đang sửa. Gõ trực tiếp vào trang.</span><span id="edit-msg"></span><button class="save">Lưu</button><button class="cancel">Hủy</button><button class="raw">Sửa mã thô</button>');
    b.querySelector('.cancel').onclick = function () { location.reload(); };
    b.querySelector('.raw').onclick = raw;
    b.querySelector('.save').onclick = async function () {
      var msg = document.getElementById('edit-msg');
      try {
        await put('/' + file + '.bak', original);
        var r = await put('/' + file, toMarkdown(sec));
        if (!r.ok) throw new Error(r.status);
        location.reload();
      } catch (e) { msg.textContent = 'Không lưu được (' + e.message + ')'; }
    };
  }
  async function raw() {
    var text = await (await fetch('/' + file, { cache: 'no-store' })).text();
    var box = document.createElement('div');
    box.id = 'edit-box';
    box.innerHTML = '<div><b></b><textarea></textarea><p></p><span><button class="save">Lưu</button> <button class="cancel">Hủy</button></span></div>';
    box.querySelector('b').textContent = file;
    var ta = box.querySelector('textarea'); ta.value = text;
    box.querySelector('.cancel').onclick = function () { box.remove(); };
    box.querySelector('.save').onclick = async function () {
      await put('/' + file + '.bak', text);
      var r = await put('/' + file, ta.value);
      if (r.ok) location.reload(); else box.querySelector('p').textContent = 'Không lưu được (' + r.status + ')';
    };
    document.body.appendChild(box);
  }
  /* Kiểm tra: đổi trang đã hiển thị ngược lại thành markdown rồi so với file gốc (bỏ khác biệt về khoảng trắng). */
  window.mxRoundtrip = async function () {
    var norm = function (s) { return s.replace(/\s+/g, ' ').replace(/\|[\s:|-]+\|/g, '|').trim(); };
    var src = await (await fetch('/' + file, { cache: 'no-store' })).text();
    var out = toMarkdown(document.querySelector('.markdown-section'));
    return { same: norm(src) === norm(out), src: src, out: out };
  };

  window.mxEdit = function (hook, vm) {
    hook.doneEach(function () {
      file = vm.route.file;
      var old = document.getElementById('edit-btn');
      if (old) old.remove();
      if (bar) { bar.remove(); bar = null; }
      if (!file) return;
      var b = document.createElement('button');
      b.id = 'edit-btn'; b.textContent = 'Sửa trang này';
      b.onclick = start;
      document.body.appendChild(b);
    });
  };
})();
