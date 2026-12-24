/* Rank Math analysiert den gespeicherten Seiteninhalt, weil die Seite kein WordPress-Textfeld hat */
wp.hooks.addFilter('rank_math_content', 'hc', () => window.hcRankMath.inhalt, 11);
window.addEventListener('load', () => setTimeout(() => window.rankMathEditor?.refresh('content'), 1200));
