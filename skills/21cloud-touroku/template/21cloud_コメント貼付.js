// 21Cloud キャッチコピー登録モーダルを開いた状態で javascript_tool に貼る
(() => {
const doc = [...document.querySelectorAll('iframe')].filter(f => f.offsetWidth > 300 && !f.id).pop().contentDocument;
const V = {
 "txtSalesPointForCopy": "",
 "txtSalesPoint100": "",
 "txtSalesPoint80": "",
 "txtSalesPointSheet": "",
 "txtHomesSalesPoint": "",
 "txtAthomeStaffComment": "",
 "txtAthomeBukkenCharmPoint": "",
 "txtYahooStaffComment": "",
 "txtStaffCommentForCopy": "",
 "txtHomesStaffComment": "",
 "txtBikoForCopy": "",
 "txtBiko300": "",
 "txtHomesBikou": "",
 "txtAthomeBikou": "",
 "txtBikou40": "",
 "txtBikouSheet": "",
 "txtYahooOtherSummary": ""
};
const r = {};
for (const [id, v] of Object.entries(V)) {
  const el = doc.querySelector('#' + id);
  if (!el) { r[id] = 'NOT FOUND'; continue; }
  el.value = v;
  ['input','keyup','change','blur'].forEach(ev => el.dispatchEvent(new Event(ev, {bubbles: true})));
  r[id] = el.value.length + (el.maxLength > 0 ? '/' + el.maxLength : '');
}
return JSON.stringify(r);
})();
