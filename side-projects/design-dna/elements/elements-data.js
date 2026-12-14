window.ELEMENTS_DATA = {
  "dividers": [
    {
      "name": "波浪线",
      "id": "wave",
      "category": "dividers",
      "type": "svg",
      "code": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 1200 30\" preserveAspectRatio=\"none\" width=\"100%\" height=\"30\"><path d=\"M0,15 C150,0 300,30 450,15 C600,0 750,30 900,15 C1050,0 1150,28 1200,15\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\"/></svg>",
      "style": ["playful", "landing-page"],
      "usage": "inline",
      "description": "流畅正弦波分隔线，适合活泼风格的页面区块分隔"
    },
    {
      "name": "锯齿线",
      "id": "zigzag",
      "category": "dividers",
      "type": "svg",
      "code": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 1200 20\" preserveAspectRatio=\"none\" width=\"100%\" height=\"20\"><polyline points=\"0,10 30,0 60,10 90,20 120,10 150,0 180,10 210,20 240,10 270,0 300,10 330,20 360,10 390,0 420,10 450,20 480,10 510,0 540,10 570,20 600,10 630,0 660,10 690,20 720,10 750,0 780,10 810,20 840,10 870,0 900,10 930,20 960,10 990,0 1020,10 1050,20 1080,10 1110,0 1140,10 1170,20 1200,10\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linejoin=\"miter\"/></svg>",
      "style": ["editorial", "fintech"],
      "usage": "inline",
      "description": "干净锐利的锯齿分隔线，适合金融科技和编辑风格排版"
    },
    {
      "name": "手绘线",
      "id": "hand-drawn",
      "category": "dividers",
      "type": "svg",
      "code": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 1200 16\" preserveAspectRatio=\"none\" width=\"100%\" height=\"16\"><path d=\"M0,8 C40,6 80,10 130,8 C180,6 220,9 280,7 C340,5 390,10 450,8 C510,6 560,9 620,8 C680,7 730,10 790,8 C850,6 900,9 960,7 C1020,5 1070,10 1130,8 C1160,7 1180,8 1200,8\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\"/></svg>",
      "style": ["literary", "playful"],
      "usage": "inline",
      "description": "略带不规则感的手绘风格线条，适合文艺、手工艺风格页面"
    }
  ],
  "patterns": [
    {
      "name": "点阵网格",
      "id": "dot-grid",
      "category": "patterns",
      "type": "svg",
      "code": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\"><circle cx=\"2\" cy=\"2\" r=\"1\" fill=\"currentColor\" opacity=\"0.4\"/></svg>",
      "style": ["dashboard", "geometric"],
      "usage": "background-image: url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20'%3E%3Ccircle cx='2' cy='2' r='1' fill='%23000' opacity='0.15'/%3E%3C/svg%3E\"); background-repeat: repeat;",
      "description": "可平铺的小圆点网格，适合仪表盘和几何风格背景"
    },
    {
      "name": "斜纹线",
      "id": "diagonal-lines",
      "category": "patterns",
      "type": "svg",
      "code": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"10\" height=\"10\"><line x1=\"0\" y1=\"10\" x2=\"10\" y2=\"0\" stroke=\"currentColor\" stroke-width=\"0.8\" opacity=\"0.3\"/></svg>",
      "style": ["editorial", "corporate"],
      "usage": "background-image: url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='10'%3E%3Cline x1='0' y1='10' x2='10' y2='0' stroke='%23000' stroke-width='0.8' opacity='0.25'/%3E%3C/svg%3E\"); background-repeat: repeat;",
      "description": "可平铺的细斜线纹理，适合编辑和企业风格背景"
    }
  ],
  "textures": [
    {
      "name": "噪点肌理",
      "id": "noise",
      "category": "textures",
      "type": "css",
      "code": ".texture-noise {\n  position: relative;\n}\n.texture-noise::after {\n  content: '';\n  position: absolute;\n  inset: 0;\n  pointer-events: none;\n  background-image: url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.04'/%3E%3C/svg%3E\");\n  background-repeat: repeat;\n  opacity: 0.5;\n}",
      "style": ["editorial", "portfolio"],
      "usage": "Add class 'texture-noise' to any container element. Or use the background-image URL directly.",
      "description": "CSS-only 噪点肌理，使用 SVG feTurbulence 滤镜，效果细腻不突兀，适合编辑和作品集风格"
    },
    {
      "name": "纸张纹理",
      "id": "paper",
      "category": "textures",
      "type": "css",
      "code": ".texture-paper {\n  position: relative;\n}\n.texture-paper::after {\n  content: '';\n  position: absolute;\n  inset: 0;\n  pointer-events: none;\n  background-image: url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='paper'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3CfeBlend in='SourceGraphic' mode='multiply'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23paper)' opacity='0.06'/%3E%3C/svg%3E\");\n  background-repeat: repeat;\n  background-size: 200px 200px;\n  opacity: 0.6;\n  mix-blend-mode: multiply;\n}",
      "style": ["literary", "artisan"],
      "usage": "Add class 'texture-paper' to any container element. Works best on light backgrounds with mix-blend-mode: multiply.",
      "description": "CSS-only 纸张颗粒感，高频 feTurbulence 模拟纸纤维质感，适合文艺和手工艺风格"
    }
  ]
};
