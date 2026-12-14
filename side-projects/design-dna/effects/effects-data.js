window.EFFECTS_DATA = {
  "libraries": [
    {
      "id": "aos",
      "name": "AOS (Animate On Scroll)",
      "cdn": {
        "css": "https://unpkg.com/aos@2.3.4/dist/aos.css",
        "js": "https://unpkg.com/aos@2.3.4/dist/aos.js"
      },
      "init": "AOS.init();",
      "usage": "<div data-aos=\"fade-up\">内容</div>",
      "bestFor": ["landing-page", "portfolio", "editorial"]
    },
    {
      "id": "animate-css",
      "name": "Animate.css",
      "cdn": {
        "css": "https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css",
        "js": null
      },
      "init": null,
      "usage": "<div class=\"animate__animated animate__fadeIn\">内容</div>",
      "bestFor": ["landing-page", "playful", "e-commerce"]
    }
  ],
  "animations": [
    {
      "name": "渐入上移",
      "id": "fade-up",
      "code": "@keyframes fadeUp { from { opacity:0; transform:translateY(20px); } to { opacity:1; transform:translateY(0); } } .fade-up { animation: fadeUp 0.6s ease-out forwards; }",
      "duration": "0.6s",
      "usage": "class=\"fade-up\"",
      "description": "元素从下方淡入"
    },
    {
      "name": "左滑入",
      "id": "slide-in-left",
      "code": "@keyframes slideInLeft { from { opacity:0; transform:translateX(-30px); } to { opacity:1; transform:translateX(0); } } .slide-in-left { animation: slideInLeft 0.5s ease-out forwards; }",
      "duration": "0.5s",
      "usage": "class=\"slide-in-left\"",
      "description": "元素从左侧滑入"
    }
  ],
  "transitions": [
    {
      "name": "卡片悬浮",
      "id": "card-hover",
      "code": ".card-hover { transition: transform 0.2s ease, box-shadow 0.2s ease; } .card-hover:hover { transform: translateY(-4px); box-shadow: 0 8px 25px rgba(0,0,0,0.15); }",
      "usage": "class=\"card-hover\"",
      "description": "hover 时轻微上移 + 阴影加深"
    },
    {
      "name": "按钮按压",
      "id": "button-press",
      "code": ".button-press { transition: transform 0.1s ease; } .button-press:active { transform: scale(0.96); }",
      "usage": "class=\"button-press\"",
      "description": "点击时轻微缩小"
    }
  ]
};
