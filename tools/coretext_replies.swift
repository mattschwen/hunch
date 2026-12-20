// Checks in CoreText what tools/shape.py checks in HarfBuzz: that the font's replies come out, glyph
// for glyph, as HarfBuzz shapes them, and that no cluster has a space in it (so a line can be
// broken between any two words).
//
//   swiftc -O -o build/coretext_replies tools/coretext_replies.swift
//   build/coretext_replies dist/Hunch-Regular.ttf build/reply-proof.json
//
// build/reply-proof.json is a list of [text, glyph ids as HarfBuzz gives them with calt, liga and
// kern on]; tools/prove.py writes it.
import Foundation
import CoreText
let url = URL(fileURLWithPath: CommandLine.arguments[1]) as CFURL
let ref = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2]))) as! [[Any]]
let descs = CTFontManagerCreateFontDescriptorsFromURL(url) as! [CTFontDescriptor]
let font = CTFontCreateWithFontDescriptor(descs[0], 1000, nil)
var same = 0, joined = 0, shown = 0
for row in ref {
    let text = row[0] as! String
    let want = (row[1] as! [NSNumber]).map { $0.intValue }
    let attr = NSAttributedString(string: text, attributes: [kCTFontAttributeName as NSAttributedString.Key: font])
    let line = CTLineCreateWithAttributedString(attr)
    var got: [Int] = [], starts = Set<Int>()
    for run in CTLineGetGlyphRuns(line) as! [CTRun] {
        let n = CTRunGetGlyphCount(run)
        var glyphs = [CGGlyph](repeating: 0, count: n), indices = [CFIndex](repeating: 0, count: n)
        CTRunGetGlyphs(run, CFRange(location: 0, length: n), &glyphs)
        CTRunGetStringIndices(run, CFRange(location: 0, length: n), &indices)
        got += glyphs.map { Int($0) }
        for i in indices { starts.insert(i) }
    }
    if got == want { same += 1 } else if shown < 5 {
        shown += 1
        print("  differs: \"\(text)\"  CoreText \(got.count) glyphs, HarfBuzz \(want.count)")
    }
    // clusters: the text between one string index and the next
    let chars = Array(text.utf16), cuts = starts.sorted() + [chars.count]
    var spans = false
    for k in 0..<(cuts.count - 1) where cuts[k + 1] - cuts[k] > 1 {
        if chars[cuts[k]..<cuts[k + 1]].contains(32) { spans = true }
    }
    if spans { joined += 1 }
}
print("CoreText, \(ref.count) texts: the same glyphs as HarfBuzz on \(same); a cluster with a space in it on \(joined)")
exit(same == ref.count && joined == 0 ? 0 : 1)
