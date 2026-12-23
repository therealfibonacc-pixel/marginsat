/*@include parts/account.js*/
/*@include parts/search.js*/
const QN = BANKMETA.index.length + CONCEPTS.reduce((a, c) => a + c.n, 0) + 490;
const T = {nav:"menus", acct:acctBtn, route:acctRoute,
  barExtra(){ return S.route.name === "home" ? "" : box6("lk-bar", false); },
  hero(){ return '<div class="hero wrap s6"><h1 class="title">What do you want to practice?</h1><p class="lead">Free SAT practice, harder than the real test. Search ' + QN.toLocaleString("en-US") + " questions in your own words.</p>" + box6("lk-home", true) + '<div class="sug">' + SUG6.map(s => '<button type="button" data-sug="' + s.toLowerCase() + '">' + s + "</button>").join("") + '</div><p class="full">Not sure? <button class="linkbtn" data-act="start" data-test="1" data-kind="full">Take a full test</button> and Margin finds your weak spots.</p></div>'; },
  back(){ const m = fullDone(), e = m.length ? estimate(m[m.length - 1]).total : null, n = nextUp(); return '<div class="hero wrap s6"><h1 class="title">' + greeting() + '</h1><p class="lead">' + (e ? "Your latest score is " + e + ". " : "") + 'What do you want to practice?</p>' + box6("lk-home", true) + '<div class="sug">' + SUG6.map(s => '<button type="button" data-sug="' + s.toLowerCase() + '">' + s + "</button>").join("") + "</div>" + (n.kind === "fresh" ? '<p class="full">Or <button class="linkbtn" data-act="start" data-test="' + n.t + '" data-kind="full">start Test ' + n.t + "</button>.</p>" : "") + "</div>"; },
  home({fresh, mid}){ return (fresh ? "" : mid) + testsSheet() + skillsSheet() + theorySheet() + scoresSheet("Student scores") + blogSheet() + reviewsSheet() + faqSheet() + whoSheet(); }
};
