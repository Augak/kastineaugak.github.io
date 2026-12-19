/* Lightweight portfolio motion enhancement.
   All decorative movement is CSS-based; no animation framework or WebGL engine is downloaded. */
(function(){
 "use strict";
 var root=document.documentElement;
 var reduce=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
 var connection=navigator.connection||navigator.mozConnection||navigator.webkitConnection;
 var saveData=Boolean(connection&&connection.saveData);
 if(!reduce&&!saveData)root.classList.add("ka-motion-enabled");
 var canvas=document.getElementById("webgl-bg");
 if(canvas){canvas.hidden=true;canvas.setAttribute("aria-hidden","true");}
 if(!document.body.classList.contains("theme-home"))return;
 var main=document.getElementById("main-content");
 var hero=main&&main.querySelector(".hero-section");
 if(!hero||main.querySelector(".ka-achievements"))return;
 var style=document.createElement("style");
 style.textContent=".ka-achievements{padding:clamp(3rem,7vw,5.5rem) 0;border-top:1px solid rgba(32,42,57,.16);background:#f3f2ee;color:#202a39}.ka-achievements-inner{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:1.5rem 2rem;align-items:center}.ka-achievements-eyebrow{margin:0 0 .65rem;font-size:.875rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase}.ka-achievements h2{margin:0 0 .65rem;font-size:clamp(1.8rem,4vw,2.5rem);line-height:1.15}.ka-achievements-copy{max-width:42rem;margin:0;font-size:1rem;line-height:1.65}.ka-achievements-link{display:inline-flex;min-height:48px;align-items:center;justify-content:center;padding:.75rem 1.1rem;border:1px solid #202a39;background:#202a39;color:#fff;text-decoration:none;font-size:1rem;font-weight:600}.ka-achievements-link:hover{background:#fff;color:#202a39}.ka-achievements-link:focus-visible{outline:3px solid #1b64c8;outline-offset:3px}@media(max-width:640px){.ka-achievements-inner{grid-template-columns:1fr;align-items:start}}";
 document.head.appendChild(style);
 var section=document.createElement("section");
 section.className="ka-achievements";
 section.setAttribute("aria-labelledby","ka-achievements-title");
 section.innerHTML="<div class=\"container\"><div class=\"ka-achievements-inner\"><div><p class=\"ka-achievements-eyebrow\">GitHub profile</p><h2 id=\"ka-achievements-title\">Achievements</h2><p class=\"ka-achievements-copy\">See the achievements currently displayed on my GitHub profile.</p></div><a class=\"ka-achievements-link\" href=\"https://github.com/Augak?tab=achievements\" target=\"_blank\" rel=\"noopener noreferrer\">View GitHub achievements</a></div></div>";
 hero.insertAdjacentElement("afterend",section);
 var milestones=document.createElement("section");
 milestones.className="ka-achievements";
 milestones.innerHTML="<div class=\"container\"><h2>Milestones and roles</h2><ul><li><strong>SomaGPT:</strong> Co-founder and CTO, working on education technology.</li><li><strong>Jobora:</strong> Product &amp; Finance Manager on the founding team, building a global job discovery service.</li><li><strong>muzi:</strong> Building a music-learning app.</li><li><strong>Gamzi and Zip Infinite:</strong> Building puzzle and game projects.</li></ul></div>";
 section.insertAdjacentElement("afterend",milestones);
 var profileLink=main.querySelector(".cta-buttons a[href=\"https://github.com/Augak\"]");
 if(profileLink)profileLink.textContent="View GitHub profile";
})();