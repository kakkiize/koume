/**
 * 梅乃園幼稚園 保護者ガイド ／ Apps Script 配信スクリプト
 * このスクリプトは FAQ シートを読み込み、Webアプリとして配信します。
 * スプレッドシートに紐づけて使用してください（拡張機能 > Apps Script）。
 */

// Webアプリにアクセスがあったときに呼ばれる
function doGet() {
  var template = HtmlService.createTemplateFromFile('Index');
  template.faqJson = JSON.stringify(getFaq());
  return template.evaluate()
    .setTitle('梅乃園幼稚園 保護者ガイド')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1.0')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

// 「FAQ」シートを読み込んで配列に変換する
function getFaq() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  if (!ss) {
    throw new Error('スプレッドシートに紐づいていません。FAQデータの入ったスプレッドシートを開き、その画面の「拡張機能 > Apps Script」からこのコードを実行してください。');
  }
  // 「FAQ」タブを探し、無ければ先頭のシートを使う
  var sheet = ss.getSheetByName('FAQ') || ss.getSheets()[0];
  if (!sheet) {
    throw new Error('シートが見つかりません。スプレッドシートにデータが入っているかご確認ください。');
  }
  var values = sheet.getDataRange().getValues();
  var out = [];
  // 1行目はヘッダーなので i=1 から
  for (var i = 1; i < values.length; i++) {
    var r = values[i];
    var cat = String(r[1] || '').trim();   // B列: カテゴリID
    var q   = String(r[2] || '').trim();   // C列: 質問
    if (!cat || !q) continue;              // 必須項目が無い行はスキップ
    out.push({
      cat: cat,
      q:   q,
      who: {
        who:  String(r[3] || '').trim(),   // D列: 誰が
        when: String(r[4] || '').trim(),   // E列: いつまでに
        what: String(r[5] || '').trim()    // F列: 何を
      },
      a: String(r[6] || '').trim(),        // G列: 回答
      c: String(r[7] || '').trim()         // H列: クッション言葉
    });
  }
  return out;
}

// ヒットしなかった検索ワードを「未ヒット検索」シートに記録する（同じ語は回数を加算）
function logMiss(q) {
  q = String(q || '').trim();
  if (q.length < 2) return;                 // 短すぎる入力は記録しない
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  if (!ss) return;
  var sh = ss.getSheetByName('未ヒット検索');
  if (!sh) {
    sh = ss.insertSheet('未ヒット検索');
    sh.appendRow(['検索ワード', '回数', '最終検索日時']);
  }
  var data = sh.getDataRange().getValues();
  for (var i = 1; i < data.length; i++) {
    if (String(data[i][0]) === q) {         // 既出なら回数+1・日時更新
      sh.getRange(i + 1, 2).setValue((Number(data[i][1]) || 0) + 1);
      sh.getRange(i + 1, 3).setValue(new Date());
      return;
    }
  }
  sh.appendRow([q, 1, new Date()]);         // 新しい語は追加
}
