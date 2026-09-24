import Foundation
import Vision
import ImageIO
struct Line: Codable { let text: String; let confidence: Float; let x: Double; let y: Double; let width: Double; let height: Double }
struct Result: Codable { let source: String; let engine: String; let lines: [Line] }
let args = CommandLine.arguments
for path in args.dropFirst(2) {
 do {
  let out = URL(fileURLWithPath: args[1]).appendingPathComponent(URL(fileURLWithPath: path).deletingPathExtension().lastPathComponent + ".json")
  if FileManager.default.fileExists(atPath: out.path) { continue }
  try autoreleasepool {
   let request = VNRecognizeTextRequest()
   request.recognitionLevel = .accurate
   request.recognitionLanguages = ["en-US"]
   request.usesLanguageCorrection = false
   let handler = VNImageRequestHandler(url: URL(fileURLWithPath: path), options: [:])
   try handler.perform([request])
   let lines = (request.results ?? []).compactMap { o -> Line? in
    guard let c = o.topCandidates(1).first else { return nil }
    let b = o.boundingBox
    return Line(text:c.string, confidence:c.confidence, x:b.origin.x, y:b.origin.y, width:b.width, height:b.height)
   }
   let result = Result(source:URL(fileURLWithPath:path).lastPathComponent,engine:"Apple Vision accurate en-US, language correction disabled",lines:lines)
   let enc = JSONEncoder(); enc.outputFormatting = [.prettyPrinted,.sortedKeys]
   try enc.encode(result).write(to:out,options:.atomic)
   print("OCR \(out.lastPathComponent): \(lines.count) lines")
   fflush(stdout)
  }
 } catch { fputs("ERROR \(path): \(error)\n",stderr) }
}
