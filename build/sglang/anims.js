  /* ============ 动画 · radix tree 生长/命中/分裂/逐出 ============ */
  builders.radix = function () {
    var root = document.getElementById("anim-radix");
    var ROWS = [
      { id: "r0",  ind: "",           label: "root",            meta: "",       always: true },
      { id: "n1",  ind: "└─ ",        label: "「你是天气助手…」", meta: "ref=1" },
      { id: "n2",  ind: "    ├─ ",    label: "「北京明天天气」",  meta: "ref=1" },
      { id: "n4",  ind: "    │    └─ ", label: "「追问：后天呢」", meta: "ref=1" },
      { id: "n3",  ind: "    └─ ",    label: "「上海今天有雨吗」", meta: "ref=1" },
      { id: "n3a", ind: "         ├─ ", label: "「有雨吗」",     meta: "ref=0" },
      { id: "n3b", ind: "         └─ ", label: "「限行吗」",     meta: "ref=1" }
    ];
    var h = '<div class="rx-tree" id="rx-tree"></div>' +
      '<div class="stat-row"><span class="stat">共享节点服务请求数<b id="rx-share">0</b></span>' +
      '<span class="stat">缓存命中 token<b id="rx-hit">0</b></span></div>' +
      '<div class="demo-narr" id="rx-narr">点击「播放」开始</div>';
    root.innerHTML = h;
    var tree = document.getElementById("rx-tree");
    ROWS.forEach(function (r) {
      var row = document.createElement("div");
      row.className = "rx-row";
      row.id = "rxr-" + r.id;
      row.innerHTML = '<span class="rx-ind">' + r.ind + '</span>' +
        '<span class="rx-node" id="rxn-' + r.id + '"><span class="rx-label">' + r.label + '</span>' +
        (r.meta ? '<span class="rx-meta" id="rxm-' + r.id + '">' + r.meta + '</span>' : '') + '</span>';
      tree.appendChild(row);
    });
    var narr = document.getElementById("rx-narr");
    function el(id) { return document.getElementById(id); }
    function show(id, cls) {
      el("rxr-" + id).style.display = "flex";
      el("rxn-" + id).className = "rx-node" + (cls ? " " + cls : "");
    }
    function flash(ids) {
      ids.forEach(function (i) { el("rxn-" + i).classList.add("hit"); });
      setTimeout(function () { ids.forEach(function (i) { el("rxn-" + i).classList.remove("hit"); }); }, 1200);
    }
    function meta(id, txt) { var m = el("rxm-" + id); if (m) m.textContent = txt; }
    function stats(share, hit) {
      el("rx-share").textContent = share;
      el("rx-hit").textContent = hit;
    }
    function reset() {
      ROWS.forEach(function (r) {
        el("rxr-" + r.id).style.display = r.always ? "flex" : "none";
        el("rxn-" + r.id).className = "rx-node";
      });
      el("rxn-n3").querySelector(".rx-label").textContent = "「上海今天有雨吗」";
      meta("n1", "ref=1"); meta("n3", "ref=1");
      stats(0, 0);
      narr.textContent = "…";
    }
    var steps = [
      function () {
        show("n1", "new"); show("n2", "new");
        stats(1, 0);
        narr.textContent = "请求 1「天气助手 + 北京明天天气」· 树是空的，全部 miss —— 完整 prefill，算完把两段挂进树";
      },
      function () {
        flash(["n1"]); show("n3", "new");
        meta("n1", "ref=2"); stats(2, 48);
        narr.textContent = "请求 2「天气助手 + 上海今天有雨吗」· 沿树最长前缀匹配：system 段命中（48 token 免算），只算自己的问题";
      },
      function () {
        flash(["n1", "n2"]); show("n4", "new");
        meta("n1", "ref=3"); stats(3, 110);
        narr.textContent = "请求 3 是多轮追问 · 命中两层（system + 上一轮），任意深度复用 —— 多轮对话就是沿树加深";
      },
      function () {
        flash(["n1"]);
        el("rxn-n3").querySelector(".rx-label").textContent = "「上海今天」";
        el("rxn-n3").className = "rx-node split";
        show("n3a"); show("n3b", "new");
        meta("n3", "ref=2"); stats(4, 152);
        narr.textContent = "请求 4「上海今天限行吗」· 失配发生在边中间 → 节点分裂：「上海今天」成为公共父节点 —— token 级粒度的来源";
      },
      function () {
        el("rxn-n4").className = "rx-node gone";
        narr.textContent = "显存吃紧 · LRU 逐出：ref=0 且最久未用的叶子被释放；被共享的内部节点（ref>0）天然受保护";
      },
      function () {
        narr.textContent = "结局 · 一份 system KV 服务了 4 条请求，152 个 token 免于重算 —— 这就是树版前缀缓存";
      }
    ];
    makeStepper("radix", { steps: steps, interval: 2400, reset: reset });
  };

  /* ============ 动画 · FCFS vs cache-aware (LPM) ============ */
  builders.csched = function () {
    var root = document.getElementById("anim-csched");
    function chips(prefix, ids) {
      return ids.map(function (d) {
        return '<span class="cs-req ' + d.p + '" id="' + prefix + d.n + '">' + d.n +
          '<span class="cs-badge" id="' + prefix + d.n + '-b"></span></span>';
      }).join("");
    }
    var REQS = [
      { n: "A1", p: "p1" }, { n: "B1", p: "p2" }, { n: "A2", p: "p1" }, { n: "B2", p: "p2" }
    ];
    var LPM = [
      { n: "A1", p: "p1" }, { n: "A2", p: "p1" }, { n: "B1", p: "p2" }, { n: "B2", p: "p2" }
    ];
    root.innerHTML =
      '<div class="cs-row"><span class="cs-lab">FCFS 到达序</span>' + chips("f-", REQS) + '</div>' +
      '<div class="cs-row"><span class="cs-lab">LPM 重排后</span>' + chips("l-", LPM) + '</div>' +
      '<div class="stat-row"><span class="stat">FCFS 命中<b id="cs-f">0 / 4</b></span>' +
      '<span class="stat">LPM 命中<b id="cs-l">0 / 4</b></span></div>' +
      '<div class="demo-narr" id="cs-narr">点击「播放」开始</div>';
    var narr = document.getElementById("cs-narr");
    function el(id) { return document.getElementById(id); }
    function badge(id, hit, txt) {
      var b = el(id + "-b");
      b.textContent = txt;
      b.className = "cs-badge " + (hit ? "cs-hit" : "cs-miss");
    }
    function reset() {
      ["f-A1", "f-B1", "f-A2", "f-B2", "l-A1", "l-A2", "l-B1", "l-B2"].forEach(function (i) {
        var b = el(i + "-b"); b.textContent = ""; b.className = "cs-badge";
      });
      el("cs-f").textContent = "0 / 4"; el("cs-l").textContent = "0 / 4";
      narr.textContent = "…";
    }
    var steps = [
      function () { narr.textContent = "设定 · A 组共享前缀 P1，B 组共享前缀 P2；显存只装得下一种前缀的缓存"; },
      function () { badge("f-A1", false, "算 P1"); narr.textContent = "FCFS · A1 到达：P1 入缓存（首算不算失误）"; },
      function () { badge("f-B1", false, "挤掉 P1"); narr.textContent = "FCFS · B1 到达：P2 入缓存，P1 被逐出"; },
      function () { badge("f-A2", false, "重算!"); narr.textContent = "FCFS · A2 到达：P1 已被逐出 → 白白重算"; },
      function () {
        badge("f-B2", false, "重算!");
        el("cs-f").textContent = "0 / 4";
        narr.textContent = "FCFS · B2 同样扑空 —— 交错执行让缓存来回失效，命中 0";
      },
      function () { badge("l-A1", false, "算 P1"); narr.textContent = "LPM 重排 · 相同前缀扎堆：A1 先算 P1"; },
      function () {
        badge("l-A2", true, "命中 ✓");
        el("cs-l").textContent = "1 / 4";
        narr.textContent = "LPM · A2 紧随其后 —— P1 还热着，直接命中";
      },
      function () { badge("l-B1", false, "算 P2"); narr.textContent = "LPM · 切到 B 组：P2 入缓存（此时 P1 已服务完，逐出无伤）"; },
      function () {
        badge("l-B2", true, "命中 ✓");
        el("cs-l").textContent = "2 / 4";
        narr.textContent = "LPM · B2 命中 —— 同样 4 条请求，重算从 2 次降到 0 次";
      },
      function () {
        narr.textContent = "结局 · 调度器「看着树」排队，把命运从到达顺序手里夺了回来；公平性由等待老化兜底";
      }
    ];
    makeStepper("csched", { steps: steps, interval: 1700, reset: reset });
  };

  /* ============ 动画 · jump-forward 结构化解码 ============ */
  builders.jumpf = function () {
    var root = document.getElementById("anim-jumpf");
    var CELLS = [
      { id: "j1", txt: '{"name": "', kind: "jump", naive: 5 },
      { id: "g1", txt: "小", kind: "gen", naive: 1 },
      { id: "g2", txt: "明", kind: "gen", naive: 1 },
      { id: "j2", txt: '", "age": ', kind: "jump", naive: 4 },
      { id: "g3", txt: "1", kind: "gen", naive: 1 },
      { id: "g4", txt: "8", kind: "gen", naive: 1 },
      { id: "j3", txt: "}", kind: "jump", naive: 1 }
    ];
    root.innerHTML = '<div class="jf-strip" id="jf-strip"></div>' +
      '<div class="stat-row"><span class="stat">jump-forward 前向次数<b id="jf-a">0</b></span>' +
      '<span class="stat">逐 token 前向次数<b id="jf-b">0</b></span></div>' +
      '<div class="demo-narr" id="jf-narr">点击「播放」开始</div>';
    var strip = document.getElementById("jf-strip");
    CELLS.forEach(function (c) {
      var d = document.createElement("div");
      d.className = "jf-c"; d.id = "jf-" + c.id; d.textContent = c.txt;
      strip.appendChild(d);
    });
    var narr = document.getElementById("jf-narr");
    var jf = 0, naive = 0;
    function el(id) { return document.getElementById(id); }
    function counts() { el("jf-a").textContent = jf; el("jf-b").textContent = naive; }
    function reset() {
      CELLS.forEach(function (c) { el("jf-" + c.id).className = "jf-c"; });
      jf = 0; naive = 0; counts();
      narr.textContent = "…";
    }
    function stepFor(c, txt) {
      return function () {
        el("jf-" + c.id).classList.add(c.kind === "jump" ? "jump" : "genc");
        if (c.kind === "gen") jf += 1;
        naive += c.naive;
        counts();
        narr.textContent = txt;
      };
    }
    var steps = [
      stepFor(CELLS[0], 'FSM 断定开头必然是 {"name": " → 整段直接写入序列，0 次前向（逐 token 则要 5 步）'),
      stepFor(CELLS[1], "「name」的值需要模型决策 → 正常前向生成"),
      stepFor(CELLS[2], "继续生成值的第 2 个 token"),
      stepFor(CELLS[3], 'FSM 又确定了 ", "age":  → 再跳一段'),
      stepFor(CELLS[4], "数字部分由模型生成"),
      stepFor(CELLS[5], "数字第 2 位"),
      stepFor(CELLS[6], "收尾的 } 也是注定的 → 跳过"),
      function () {
        narr.textContent = "结局 · 4 次前向 vs 逐 token 的 14 次 ≈ 3.5×，且格式合法性 100% —— 骨架越重的 JSON 赚得越多";
      }
    ];
    makeStepper("jumpf", { steps: steps, interval: 1500, reset: reset });
  };
