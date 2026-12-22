(() => {
  const script = document.currentScript;
  const server = new URL(script.src);
  const host = document.createElement("div");
  // Shadow DOM: the shop's CSS cannot reach in, and ours cannot leak out
  const root = host.attachShadow({ mode: "closed" });
  root.innerHTML = `<style>
    .box { position: fixed; right: 1rem; bottom: 1rem; width: 20rem; font: 15px/1.5 system-ui, sans-serif; color: #1b1b1b; }
    .panel { background: #fff; border: 1px solid #bbb; border-radius: 8px; padding: .75rem; }
    .log { height: 14rem; overflow: auto; } .me { text-align: right; color: #0b5; }
    button { font: inherit; padding: .3rem .7rem; } input { font: inherit; width: 100%; box-sizing: border-box; margin: .2rem 0; }
  </style><div class="box"><div class="panel" hidden><div class="log" aria-live="polite"></div>
    <form class="ask"><input aria-label="Question" placeholder="প্রশ্ন লিখুন"></form>
    <form class="contact" hidden><input name="name" placeholder="নাম" required><input name="phone" placeholder="ফোন" required><button>পাঠান</button></form>
    </div><button class="open">Chat</button></div>`;
  document.body.append(host);
  const $ = (s) => root.querySelector(s);
  let socket, reply;
  const line = (text, who) => { const p = document.createElement("p"); p.className = who; p.textContent = text; $(".log").append(p); p.scrollIntoView(); return p; };

  function connect() {
    // Only now, so a visitor who never chats costs nothing
    socket = new WebSocket(`${server.origin.replace(/^http/, "ws")}/ws/widget?key=${encodeURIComponent(script.dataset.key)}`);
    socket.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.type === "delta") reply.append(msg.text);
      if (msg.type === "done") $(".contact").hidden = !msg.ask_contact;
      if (msg.type === "ticket") { $(".contact").hidden = true; line("ধন্যবাদ, আমরা যোগাযোগ করব।", "bot"); }
      if (msg.type === "error") line(msg.message, "bot");
    };
    return new Promise((ok) => { socket.onopen = ok; });
  }
  $(".open").onclick = () => { $(".panel").hidden = !$(".panel").hidden; };
  $(".ask").onsubmit = async (event) => {
    event.preventDefault();
    const text = $(".ask input").value.trim();
    if (!text) return;
    $(".ask input").value = "";
    line(text, "me"); reply = line("", "bot");
    if (socket?.readyState !== WebSocket.OPEN) await connect();
    socket.send(JSON.stringify({ type: "question", text }));
  };
  $(".contact").onsubmit = (event) => {
    event.preventDefault();
    const data = new FormData(event.target);
    socket.send(JSON.stringify({ type: "contact", name: data.get("name"), phone: data.get("phone") }));
  };
})();
