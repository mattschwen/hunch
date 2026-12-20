// What one more instance of a variable font costs in CoreText, step by step, the way a browser
// asks for it (Skia: a copy of the font with a variation, then its tables for HarfBuzz, then
// advances and outlines).  For finding out what in a font makes an instance slow.
//
//   swiftc -O -o build/instance_cost tools/instance_cost.swift
//   build/instance_cost dist/Hunch-Regular.ttf [how many instances, default 60]
import Foundation
import CoreText
import CoreGraphics

let path = CommandLine.arguments[1]
let count = CommandLine.arguments.count > 2 ? Int(CommandLine.arguments[2]) ?? 60 : 60
let data = try! Data(contentsOf: URL(fileURLWithPath: path)) as CFData
let cg = CGFont(CGDataProvider(data: data)!)!
let base = CTFontCreateWithGraphicsFont(cg, 20, nil, nil)
func tag(_ s: String) -> UInt32 { var v: UInt32 = 0; for c in s.utf8 { v = (v << 8) | UInt32(c) }; return v }
func now() -> Double { return Double(DispatchTime.now().uptimeNanoseconds) / 1e6 }
let axes = (CTFontCopyVariationAxes(base) as? [[CFString: Any]]) ?? []
let have = Set(axes.compactMap { ($0[kCTFontVariationAxisIdentifierKey] as? NSNumber)?.uint32Value })
var text = Array("I am so happy you came, this is wonderful news!".utf16)
var glyphs = [CGGlyph](repeating: 0, count: text.count)
CTFontGetGlyphsForCharacters(base, &text, &glyphs, text.count)
var steps: [String: [Double]] = [:]
func took(_ name: String, _ t: Double) { steps[name, default: []].append(t) }
var keep: [CTFont] = []
for i in 0..<count {
    var v: [NSNumber: NSNumber] = [:]
    // a different set of values each time: the typing kick, and the three clocks, where the font has them
    for (name, value) in [("KICK", Double(i + 1) / Double(count + 1)), ("TIMC", Double(i % 7) / 7), ("TIMS", Double(i % 5) / 5 - 0.4), ("JITR", Double(i % 3) / 3)] where have.contains(tag(name)) {
        v[NSNumber(value: tag(name))] = NSNumber(value: value)
    }
    if v.isEmpty, let first = axes.first, let id = first[kCTFontVariationAxisIdentifierKey] as? NSNumber,
       let lo = first[kCTFontVariationAxisMinimumValueKey] as? NSNumber, let hi = first[kCTFontVariationAxisMaximumValueKey] as? NSNumber {
        v[id] = NSNumber(value: lo.doubleValue + (hi.doubleValue - lo.doubleValue) * Double(i + 1) / Double(count + 1))
    }
    var t = now()
    let desc = CTFontDescriptorCreateWithAttributes([kCTFontVariationAttribute: v] as CFDictionary)
    let f = CTFontCreateCopyWithAttributes(base, 0, nil, desc)
    took("1 the copy with a variation", now() - t)
    t = now()
    _ = CTFontCopyVariationAxes(f)
    took("2 its axes listed", now() - t)
    t = now()
    var bytes = 0
    for name in ["GSUB", "GPOS", "GDEF", "cmap", "head", "hhea", "maxp", "OS/2", "name", "post", "kern", "morx", "fvar", "avar"] {
        if let table = CTFontCopyTable(f, CTFontTableTag(tag(name)), []) { bytes += CFDataGetLength(table) }
    }
    took("3 its tables copied (" + String(bytes / 1024) + " KB)", now() - t)
    t = now()
    var adv = [CGSize](repeating: .zero, count: glyphs.count)
    CTFontGetAdvancesForGlyphs(f, .horizontal, glyphs, &adv, glyphs.count)
    took("4 advances of 47 glyphs", now() - t)
    t = now()
    var boxes = [CGRect](repeating: .zero, count: glyphs.count)
    CTFontGetBoundingRectsForGlyphs(f, .horizontal, glyphs, &boxes, glyphs.count)
    took("5 boxes of 47 glyphs", now() - t)
    t = now()
    for g in glyphs.prefix(12) { _ = CTFontCreatePathForGlyph(f, g, nil) }
    took("6 outlines of 12 glyphs", now() - t)
    t = now()
    let attr = NSAttributedString(string: "I am so happy you came, this is wonderful news!", attributes: [kCTFontAttributeName as NSAttributedString.Key: f])
    _ = CTLineGetTypographicBounds(CTLineCreateWithAttributedString(attr), nil, nil, nil)
    took("7 a line shaped by CoreText itself", now() - t)
    keep.append(f)
}
print(path, "-", axes.count, "axes,", count, "instances; the middle value of each step, in ms")
var sum = 0.0
for name in steps.keys.sorted() {
    let s = steps[name]!.sorted(), mid = s[s.count / 2]
    if !name.hasPrefix("7") { sum += mid }
    print(String(format: "  %@: %.3f  (least %.3f, most %.3f)", name, mid, s.first!, s.last!))
}
print(String(format: "  steps 1 to 6 together: %.2f ms", sum))
