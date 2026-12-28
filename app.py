import json
import os
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
DATA_FILE = "sorry_box_data.json"

DEFAULT_DATA = {
    "wife_name": "My Love",
    "your_name": "Yours Always",
    "letter": (
        "I am truly sorry for hurting you and letting you down. "
        "You mean the world to me, and seeing you upset breaks my heart. "
        "I don't ever want to take your patience, kindness, or love for granted. "
        "Please let me make this right—today and every day after."
    ),
    "reasons": [
        "The way your smile instantly makes any bad day disappear.",
        "How kind, patient, and thoughtful you are with everyone around you.",
        "The warmth and peace I feel just being in the same room with you.",
        "Your laugh—it is still my favorite sound in the entire world.",
        "How you always push me to be a better person.",
        "The little things you do every day that make our house feel like home.",
        "Because even on our hardest days, there is no one else I want by my side."
    ],
    "coupons": [
        {"id": 1, "title": "Dinner Date — Your Choice", "desc": "Anywhere you want to eat, zero complaints.", "claimed": False},
        {"id": 2, "title": "30-Minute Shoulder Massage", "desc": "Redeemable tonight or whenever you're tired.", "claimed": False},
        {"id": 3, "title": "Movie Night Control", "desc": "You pick the movie and all the snacks.", "claimed": False},
        {"id": 4, "title": "Chore-Free Day", "desc": "I handle everything around the house today.", "claimed": False},
        {"id": 5, "title": "Surprise Dessert Run", "desc": "Ice cream, cake, or chocolate—delivered immediately.", "claimed": False},
    ],
    "forgiven": False,
}


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_DATA.copy()


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>A Virtual Sorry Box For You</title>
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,500&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg-1: #fff5f7;
      --bg-2: #ffe3ec;
      --rose: #d6456b;
      --rose-dark: #a62c4d;
      --gold: #d4a373;
      --ink: #3a262c;
      --card: rgba(255, 255, 255, 0.88);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'Inter', sans-serif;
      color: var(--ink);
      min-height: 100vh;
      background: radial-gradient(circle at top, var(--bg-1), var(--bg-2));
      overflow-x: hidden;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 24px 16px 60px;
    }

    h1, h2, h3, .serif { font-family: 'Playfair Display', serif; }

    /* Top Bar */
    .top-bar {
      width: 100%;
      max-width: 820px;
      display: flex;
      justify-content: flex-end;
      margin-bottom: 12px;
      z-index: 10;
    }

    .btn-outline {
      background: rgba(255,255,255,0.75);
      border: 1px solid rgba(214, 69, 107, 0.3);
      color: var(--rose-dark);
      padding: 8px 16px;
      border-radius: 999px;
      font-size: 0.85rem;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.2s ease;
    }
    .btn-outline:hover { background: #fff; transform: translateY(-1px); }

    /* Landing Gift Box */
    #box-stage {
      text-align: center;
      margin-top: 8vh;
      transition: opacity 0.6s ease, transform 0.6s ease;
    }

    #box-stage h1 {
      font-size: clamp(2rem, 5vw, 3rem);
      color: var(--rose-dark);
      margin-bottom: 10px;
    }

    #box-stage p {
      color: #7c5661;
      margin-bottom: 48px;
      font-size: 1.05rem;
    }

    .gift-wrapper {
      position: relative;
      width: 180px;
      height: 160px;
      margin: 0 auto;
      cursor: pointer;
      animation: float 3s ease-in-out infinite;
    }

    @keyframes float {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-10px); }
    }

    .gift-body {
      position: absolute;
      bottom: 0;
      width: 180px;
      height: 125px;
      background: linear-gradient(145deg, #e0577c, #bd3358);
      border-radius: 10px;
      box-shadow: 0 20px 35px rgba(166, 44, 77, 0.28);
    }

    .gift-body::after {
      content: "";
      position: absolute;
      left: 50%;
      transform: translateX(-50%);
      width: 28px;
      height: 100%;
      background: linear-gradient(to right, #f3d5b5, #d4a373, #f3d5b5);
    }

    .gift-lid {
      position: absolute;
      top: 12px;
      left: -10px;
      width: 200px;
      height: 40px;
      background: linear-gradient(145deg, #ec6c8f, #c93b61);
      border-radius: 8px;
      box-shadow: 0 8px 18px rgba(166, 44, 77, 0.22);
      transition: transform 0.7s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.6s ease;
      z-index: 2;
    }

    .gift-lid::after {
      content: "";
      position: absolute;
      left: 50%;
      transform: translateX(-50%);
      width: 28px;
      height: 100%;
      background: linear-gradient(to right, #f3d5b5, #d4a373, #f3d5b5);
    }

    .bow {
      position: absolute;
      top: -22px;
      left: 50%;
      transform: translateX(-50%);
      width: 64px;
      height: 30px;
    }

    .bow::before, .bow::after {
      content: "";
      position: absolute;
      width: 34px;
      height: 28px;
      border: 6px solid #e6be94;
      border-radius: 50% 50% 0 50%;
      transform: rotate(25deg);
    }
    .bow::after {
      right: 0;
      border-radius: 50% 50% 50% 0;
      transform: rotate(-25deg);
    }

    .gift-wrapper.open .gift-lid {
      transform: translateY(-75px) rotate(-14deg);
      opacity: 0;
    }

    .tap-hint {
      margin-top: 28px;
      font-size: 0.9rem;
      color: var(--rose);
      letter-spacing: 0.08em;
      text-transform: uppercase;
      font-weight: 600;
    }

    /* Main Content After Opening */
    #box-content {
      display: none;
      width: 100%;
      max-width: 820px;
      animation: fadeUp 0.8s ease forwards;
    }

    @keyframes fadeUp {
      from { opacity: 0; transform: translateY(24px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .header {
      text-align: center;
      margin-bottom: 28px;
    }
    .header h1 {
      font-size: clamp(1.9rem, 4.5vw, 2.7rem);
      color: var(--rose-dark);
      margin-bottom: 6px;
    }
    .header p { color: #7c5661; }

    /* Tabs */
    .tabs {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
      gap: 12px;
      margin-bottom: 24px;
    }

    .tab-btn {
      background: var(--card);
      border: 1px solid rgba(214, 69, 107, 0.18);
      border-radius: 16px;
      padding: 16px 12px;
      cursor: pointer;
      font-weight: 500;
      color: var(--ink);
      transition: all 0.25s ease;
      box-shadow: 0 6px 16px rgba(166, 44, 77, 0.06);
    }

    .tab-btn:hover, .tab-btn.active {
      background: var(--rose);
      color: #fff;
      transform: translateY(-2px);
      box-shadow: 0 10px 22px rgba(214, 69, 107, 0.28);
    }

    /* Panel Card */
    .panel {
      display: none;
      background: var(--card);
      backdrop-filter: blur(10px);
      border: 1px solid rgba(255, 255, 255, 0.9);
      border-radius: 22px;
      padding: 32px 28px;
      box-shadow: 0 16px 40px rgba(166, 44, 77, 0.1);
      margin-bottom: 28px;
    }
    .panel.active { display: block; animation: fadeUp 0.4s ease; }

    .letter-text {
      font-family: 'Playfair Display', serif;
      font-size: 1.2rem;
      line-height: 1.85;
      color: #4a2c35;
      white-space: pre-line;
      margin: 16px 0 24px;
    }

    .signature {
      font-family: 'Playfair Display', serif;
      font-style: italic;
      font-size: 1.25rem;
      color: var(--rose-dark);
      text-align: right;
    }

    /* Reasons Deck */
    .reason-card {
      background: linear-gradient(135deg, #fff, #fff0f4);
      border: 1px solid rgba(214, 69, 107, 0.2);
      border-radius: 18px;
      padding: 40px 24px;
      text-align: center;
      min-height: 190px;
      display: flex;
      flex-direction: column;
      justify-content: center;
      align-items: center;
      margin: 18px 0;
    }

    .reason-card p {
      font-family: 'Playfair Display', serif;
      font-size: 1.35rem;
      color: var(--rose-dark);
      line-height: 1.5;
    }

    .reason-controls {
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 16px;
    }

    /* Coupons */
    .coupon-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 14px;
      margin-top: 16px;
    }

    .coupon {
      border: 2px dashed rgba(214, 69, 107, 0.35);
      border-radius: 14px;
      padding: 18px;
      background: #fff;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
      transition: transform 0.2s ease;
    }
    .coupon:hover { transform: translateY(-2px); }
    .coupon.claimed {
      background: #fff4f7;
      border-style: solid;
      border-color: var(--rose);
      opacity: 0.85;
    }

    .btn-primary {
      background: var(--rose);
      color: #fff;
      border: none;
      padding: 10px 18px;
      border-radius: 999px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.2s ease;
    }
    .btn-primary:hover { background: var(--rose-dark); transform: translateY(-1px); }
    .btn-primary:disabled { background: #c99aa8; cursor: default; transform: none; }

    /* Virtual Hugs */
    .hug-actions {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 14px;
      margin-top: 20px;
    }

    .hug-message {
      text-align: center;
      margin-top: 20px;
      min-height: 28px;
      font-style: italic;
      color: var(--rose-dark);
      font-size: 1.05rem;
    }

    /* Forgiveness Box */
    .forgive-box {
      text-align: center;
      background: var(--card);
      border-radius: 22px;
      padding: 28px 24px;
      box-shadow: 0 12px 30px rgba(166, 44, 77, 0.08);
    }

    .forgive-actions {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 14px;
      margin-top: 18px;
    }

    #forgive-status {
      margin-top: 18px;
      font-weight: 500;
      color: var(--rose-dark);
      min-height: 24px;
    }

    /* Floating Particles */
    .particle {
      position: fixed;
      pointer-events: none;
      font-size: 1.6rem;
      z-index: 999;
      animation: rise 2.4s ease-out forwards;
    }

    @keyframes rise {
      0% { opacity: 1; transform: translateY(0) scale(0.8) rotate(0deg); }
      100% { opacity: 0; transform: translateY(-220px) scale(1.4) rotate(25deg); }
    }

    /* Modal */
    .modal-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(58, 38, 44, 0.45);
      backdrop-filter: blur(4px);
      justify-content: center;
      align-items: center;
      z-index: 100;
      padding: 16px;
    }
    .modal-backdrop.open { display: flex; }

    .modal {
      background: #fff;
      border-radius: 20px;
      padding: 28px;
      width: 100%;
      max-width: 480px;
      box-shadow: 0 20px 50px rgba(0,0,0,0.2);
    }

    .modal label {
      display: block;
      font-size: 0.85rem;
      font-weight: 600;
      margin: 12px 0 6px;
      color: #6b4852;
    }

    .modal input, .modal textarea {
      width: 100%;
      padding: 10px 12px;
      border: 1px solid #e5ccd3;
      border-radius: 10px;
      font-family: inherit;
      font-size: 0.95rem;
    }
    .modal textarea { min-height: 110px; resize: vertical; }

    .modal-footer {
      display: flex;
      justify-content: flex-end;
      gap: 10px;
      margin-top: 20px;
    }
  </style>
</head>
<body>

  <div class="top-bar">
    <button class="btn-outline" onclick="openModal()">✏️ Personalize</button>
  </div>

  <!-- Stage 1: Closed Gift Box -->
  <div id="box-stage">
    <h1>For <span id="stage-name"></span></h1>
    <p>I put together a small box of things I want you to know.</p>
    <div class="gift-wrapper" id="gift-box" onclick="openGiftBox()">
      <div class="gift-lid"><div class="bow"></div></div>
      <div class="gift-body"></div>
    </div>
    <div class="tap-hint">Tap the box to open</div>
  </div>

  <!-- Stage 2: Inside the Virtual Sorry Box -->
  <div id="box-content">
    <div class="header">
      <h1>I'm Truly Sorry, <span id="header-name"></span></h1>
      <p>Open each keepsake whenever you're ready.</p>
    </div>

    <div class="tabs">
      <button class="tab-btn active" onclick="switchTab('letter', this)">💌 Apology Letter</button>
      <button class="tab-btn" onclick="switchTab('reasons', this)">✨ Reasons I Love You</button>
      <button class="tab-btn" onclick="switchTab('coupons', this)">🎟️ Peace Coupons</button>
      <button class="tab-btn" onclick="switchTab('hugs', this)">🌹 Roses & Hugs</button>
    </div>

    <!-- Panel 1: Letter -->
    <div id="panel-letter" class="panel active">
      <h2>Dear <span id="letter-name"></span>,</h2>
      <div class="letter-text" id="letter-body"></div>
      <div class="signature">— <span id="letter-sign"></span></div>
    </div>

    <!-- Panel 2: Reasons -->
    <div id="panel-reasons" class="panel">
      <h2>A Few Reasons I Adore You</h2>
      <div class="reason-card">
        <p id="reason-text"></p>
      </div>
      <div class="reason-controls">
        <button class="btn-outline" onclick="changeReason(-1)">← Previous</button>
        <span id="reason-counter"></span>
        <button class="btn-primary" onclick="changeReason(1)">Next →</button>
      </div>
    </div>

    <!-- Panel 3: Coupons -->
    <div id="panel-coupons" class="panel">
      <h2>Peace Offering Coupons</h2>
      <p style="color:#7c5661; margin-top:4px;">Tap any coupon to claim it—I'll honor every single one.</p>
      <div class="coupon-grid" id="coupon-grid"></div>
    </div>

    <!-- Panel 4: Roses & Hugs -->
    <div id="panel-hugs" class="panel">
      <h2>Virtual Roses & Warm Hugs</h2>
      <p style="color:#7c5661; margin-top:4px;">Tap below to send yourself a little extra love right now.</p>
      <div class="hug-actions">
        <button class="btn-primary" onclick="sendAffection('🌹', 'Sending you a dozen virtual roses (and real ones soon).')">Send Roses 🌹</button>
        <button class="btn-primary" onclick="sendAffection('🤗', 'Wrapping you in the tightest, longest hug.')">Warm Hug 🤗</button>
        <button class="btn-primary" onclick="sendAffection('🍫', 'Emergency chocolate & sweets delivery incoming!')">Sweet Treat 🍫</button>
      </div>
      <div class="hug-message" id="hug-msg"></div>
    </div>

    <!-- Forgiveness Prompt -->
    <div class="forgive-box">
      <h3>Can we talk and start fresh?</h3>
      <div class="forgive-actions">
        <button class="btn-primary" onclick="respondForgive(true)">Yes, I forgive you ❤️</button>
        <button class="btn-outline" onclick="respondForgive(false)">Still a little mad... 🥺</button>
      </div>
      <div id="forgive-status"></div>
    </div>
  </div>

  <!-- Personalize Modal -->
  <div class="modal-backdrop" id="modal-backdrop">
    <div class="modal">
      <h3>Personalize Your Sorry Box</h3>
      <label for="input-wife">Her Name</label>
      <input id="input-wife" type="text" />

      <label for="input-you">Your Name</label>
      <input id="input-you" type="text" />

      <label for="input-letter">Your Apology Letter</label>
      <textarea id="input-letter"></textarea>

      <div class="modal-footer">
        <button class="btn-outline" onclick="closeModal()">Cancel</button>
        <button class="btn-primary" onclick="savePersonalization()">Save Changes</button>
      </div>
    </div>
  </div>

  <script>
    let appData = {{ data | tojson }};
    let reasonIndex = 0;
    const madReplies = [
      "That's completely fair. Take all the time you need—I'm here whenever you're ready.",
      "I understand. I'll keep working to earn back your smile.",
      "No rush at all. Meanwhile, feel free to claim all the peace coupons above."
    ];
    let madClickCount = 0;

    function renderAll() {
      document.getElementById("stage-name").textContent = appData.wife_name;
      document.getElementById("header-name").textContent = appData.wife_name;
      document.getElementById("letter-name").textContent = appData.wife_name;
      document.getElementById("letter-body").textContent = appData.letter;
      document.getElementById("letter-sign").textContent = appData.your_name;

      renderReason();
      renderCoupons();

      if (appData.forgiven) {
        document.getElementById("forgive-status").textContent =
          "Thank you for forgiving me. I love you so much! ❤️";
      }
    }

    function openGiftBox() {
      const box = document.getElementById("gift-box");
      box.classList.add("open");
      burstParticles(["❤️", "🌹", "✨", "💐"], 18);

      setTimeout(() => {
        document.getElementById("box-stage").style.display = "none";
        document.getElementById("box-content").style.display = "block";
      }, 650);
    }

    function switchTab(tabId, btn) {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("panel-" + tabId).classList.add("active");
    }

    function renderReason() {
      const reasons = appData.reasons;
      document.getElementById("reason-text").textContent = `"${reasons[reasonIndex]}"`;
      document.getElementById("reason-counter").textContent = `${reasonIndex + 1} / ${reasons.length}`;
    }

    function changeReason(step) {
      reasonIndex = (reasonIndex + step + appData.reasons.length) % appData.reasons.length;
      renderReason();
    }

    function renderCoupons() {
      const grid = document.getElementById("coupon-grid");
      grid.innerHTML = "";
      appData.coupons.forEach(c => {
        const div = document.createElement("div");
        div.className = "coupon" + (c.claimed ? " claimed" : "");
        div.innerHTML = `
          <div>
            <h4 class="serif" style="color:var(--rose-dark); margin-bottom:4px;">${c.title}</h4>
            <p style="font-size:0.88rem; color:#6b4852;">${c.desc}</p>
          </div>
          <button class="btn-primary" ${c.claimed ? "disabled" : ""} onclick="claimCoupon(${c.id})">
            ${c.claimed ? "CLAIMED ❤️" : "Claim Coupon"}
          </button>
        `;
        grid.appendChild(div);
      });
    }

    async function claimCoupon(id) {
      const res = await fetch("/api/claim-coupon", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id })
      });
      appData = await res.json();
      renderCoupons();
      burstParticles(["✨", "🎟️", "❤️"], 10);
    }

    function sendAffection(emoji, msg) {
      document.getElementById("hug-msg").textContent = msg;
      burstParticles([emoji, "❤️", "✨"], 14);
    }

    async function respondForgive(isForgiven) {
      if (isForgiven) {
        const res = await fetch("/api/forgive", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ forgiven: true })
        });
        appData = await res.json();
        document.getElementById("forgive-status").textContent =
          "Thank you for forgiving me. I love you more than words can say! ❤️";
        burstParticles(["❤️", "💖", "🌹", "✨"], 26);
      } else {
        document.getElementById("forgive-status").textContent =
          madReplies[madClickCount % madReplies.length];
        madClickCount++;
      }
    }

    function burstParticles(emojis, count) {
      for (let i = 0; i < count; i++) {
        const el = document.createElement("div");
        el.className = "particle";
        el.textContent = emojis[Math.floor(Math.random() * emojis.length)];
        el.style.left = (15 + Math.random() * 70) + "vw";
        el.style.top = (45 + Math.random() * 35) + "vh";
        el.style.animationDuration = (1.6 + Math.random() * 1.2) + "s";
        document.body.appendChild(el);
        setTimeout(() => el.remove(), 2600);
      }
    }

    function openModal() {
      document.getElementById("input-wife").value = appData.wife_name;
      document.getElementById("input-you").value = appData.your_name;
      document.getElementById("input-letter").value = appData.letter;
      document.getElementById("modal-backdrop").classList.add("open");
    }

    function closeModal() {
      document.getElementById("modal-backdrop").classList.remove("open");
    }

    async function savePersonalization() {
      const payload = {
        wife_name: document.getElementById("input-wife").value.trim() || "My Love",
        your_name: document.getElementById("input-you").value.trim() || "Yours Always",
        letter: document.getElementById("input-letter").value.trim() || appData.letter
      };
      const res = await fetch("/api/personalize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      appData = await res.json();
      renderAll();
      closeModal();
    }

    renderAll();
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, data=load_data())


@app.route("/api/claim-coupon", methods=["POST"])
def claim_coupon():
    data = load_data()
    coupon_id = request.json.get("id")
    for coupon in data["coupons"]:
        if coupon["id"] == coupon_id:
            coupon["claimed"] = True
            break
    save_data(data)
    return jsonify(data)


@app.route("/api/personalize", methods=["POST"])
def personalize():
    data = load_data()
    payload = request.json
    data["wife_name"] = payload.get("wife_name", data["wife_name"])
    data["your_name"] = payload.get("your_name", data["your_name"])
    data["letter"] = payload.get("letter", data["letter"])
    save_data(data)
    return jsonify(data)


@app.route("/api/forgive", methods=["POST"])
def forgive():
    data = load_data()
    data["forgiven"] = bool(request.json.get("forgiven", False))
    save_data(data)
    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
