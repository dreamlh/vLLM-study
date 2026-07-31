  /* ============ 动画 · 块量化打包 ============ */
  builders.qpack = function () {
    var root = document.getElementById("anim-qpack");
    var W = [0.82, -0.44, 1.20, 0.05, -0.97, 0.61, -0.13, 0.30];
    var CODES = [5, -3, 7, 0, -6, 4, -1, 2];
    var h = '<div class="qp-row"><span class="qp-lab">FP16 权重 · 16 B</span>';
    W.forEach(function (w, i) { h += '<span class="qp-c" id="qpw-' + i + '">' + w.toFixed(2) + '</span>'; });
    h += '</div><div class="qp-row"><span class="qp-lab"></span><span class="qp-scale" id="qp-scale">scale = 1.20 ÷ 7 ≈ 0.171</span></div>';
    h += '<div class="qp-row"><span class="qp-lab">4-bit 码字</span>';
    CODES.forEach(function (c, i) { h += '<span class="qp-c" id="qpc-' + i + '"></span>'; });
    h += '</div><div class="qp-row"><span class="qp-lab">打包结果 · 6 B</span><span class="qp-pack" id="qp-pack"><span class="ps">scale 2B</span><span class="pc">8 × 4bit = 4B</span></span></div>';
    h += '<div class="stat-row"><span class="stat">压缩比<b id="qp-ratio">—</b></span></div>';
    h += '<div class="demo-narr" id="qp-narr">点击「播放」开始</div>';
    root.innerHTML = h;
    var narr = document.getElementById("qp-narr");
    function el(id) { return document.getElementById(id); }
    function reset() {
      W.forEach(function (_, i) { el("qpw-" + i).className = "qp-c"; el("qpc-" + i).className = "qp-c"; el("qpc-" + i).textContent = ""; });
      el("qp-scale").style.opacity = "0";
      el("qp-pack").style.opacity = "0";
      el("qp-ratio").textContent = "—";
      narr.textContent = "…";
    }
    var steps = [
      function () { narr.textContent = "一块 8 个 FP16 权重，共 16 字节（真实 Q4_0 为 32 个/块）"; },
      function () {
        el("qpw-2").classList.add("mx");
        narr.textContent = "第一步 · 找块内最大绝对值：|1.20| —— 它将决定整块的缩放";
      },
      function () {
        el("qp-scale").style.opacity = "1";
        narr.textContent = "第二步 · scale = 最大值 ÷ 7（4-bit 有符号整数的范围是 -8~7）";
      },
      function () {
        CODES.forEach(function (c, i) {
          el("qpc-" + i).classList.add("code");
          el("qpc-" + i).textContent = c;
        });
        narr.textContent = "第三步 · 每个权重 ÷ scale 后四舍五入：0.82÷0.171≈5，-0.44÷0.171≈-3 ……";
      },
      function () {
        el("qp-pack").style.opacity = "1";
        el("qp-ratio").textContent = "16B → 6B ≈ 2.7×";
        narr.textContent = "第四步 · 打包：1 个 FP16 scale + 8 个 4-bit 码 = 6 字节 —— 解码时 w ≈ code × scale，一次乘法";
      },
      function () {
        narr.textContent = "弱点 · 若块里混进一个 outlier，scale 被撑大、其余权重精度全毁 —— K-quant 的超块（scale 再量化）与 imatrix（保护重要权重）都是对这个弱点的修补";
      },
      function () {
        narr.textContent = "结局 · 无校准、即到即量、SIMD 一条指令解一串 —— 这就是 GGUF 动物园全部成员的共同地基";
      }
    ];
    makeStepper("qpack", { steps: steps, interval: 2100, reset: reset });
  };

  /* ============ 动画 · -ngl 层级 offload ============ */
  builders.offload = function () {
    var root = document.getElementById("anim-offload");
    var NL = 12;
    var h = '<div class="ol-zone" id="ol-gpu"><span class="z-lab">GPU</span></div>';
    h += '<div class="ol-zone" id="ol-cpu"><span class="z-lab">CPU</span></div>';
    h += '<div class="stat-row"><span class="stat">显存占用<b><span class="ol-vram"><i id="ol-vbar"></i></span></b></span>';
    h += '<span class="stat">生成速度<b id="ol-tps">—</b></span></div>';
    h += '<div class="demo-narr" id="ol-narr">点击「播放」开始</div>';
    root.innerHTML = h;
    var cpu = document.getElementById("ol-cpu"), gpu = document.getElementById("ol-gpu");
    var chips = [];
    for (var i = 0; i < NL; i++) {
      var c = document.createElement("span");
      c.className = "ol-chip"; c.textContent = "L" + (i + 1); c.id = "olc-" + i;
      cpu.appendChild(c); chips.push(c);
    }
    var kv = document.createElement("span");
    kv.className = "ol-chip kv"; kv.textContent = "KV cache"; kv.id = "olc-kv";
    cpu.appendChild(kv);
    var narr = document.getElementById("ol-narr");
    function stats(vramGB, tps) {
      document.getElementById("ol-vbar").style.width = (vramGB / 6 * 100) + "%";
      document.getElementById("ol-tps").textContent = tps + " tok/s";
    }
    function toGPU(n) {
      for (var i = 0; i < n; i++) {
        chips[i].classList.add("gpu");
        gpu.appendChild(chips[i]);
      }
    }
    function reset() {
      chips.forEach(function (c) { c.classList.remove("gpu"); cpu.appendChild(c); });
      kv.classList.remove("gpu");
      cpu.appendChild(kv);
      stats(0, "—");
      narr.textContent = "…";
    }
    var steps = [
      function () {
        stats(0, "4.2");
        narr.textContent = "-ngl 0 · 全部在 CPU 内存：SIMD 拼尽全力也只有内存带宽的速度";
      },
      function () {
        toGPU(4); stats(1.4, "6.8");
        narr.textContent = "-ngl 4 · 前 4 层搬进显存：这 4 层的权重访存改走 GPU 带宽，立刻见效";
      },
      function () {
        toGPU(8); stats(2.8, "12.5");
        narr.textContent = "-ngl 8 · 层越多越快 —— 每一层 offload 都是纯赚";
      },
      function () {
        toGPU(12); stats(4.2, "21");
        narr.textContent = "-ngl 12 · 层全部上卡，但 KV cache 还在 CPU：每个 token 仍要跨边界搬运激活与 KV";
      },
      function () {
        kv.classList.add("gpu"); gpu.appendChild(kv);
        stats(4.8, "38");
        narr.textContent = "KV cache 也上卡 · 边界搬运消失，速度跳变最大 —— 这就是「装得下就全放」的原因";
      },
      function () {
        narr.textContent = "结局 · -ngl 是端侧第一旋钮：4.2 → 38 tok/s（9×）。Mac 统一内存天然无此边界 —— Metal 后端默认全量";
      }
    ];
    makeStepper("offload", { steps: steps, interval: 2300, reset: reset });
  };
