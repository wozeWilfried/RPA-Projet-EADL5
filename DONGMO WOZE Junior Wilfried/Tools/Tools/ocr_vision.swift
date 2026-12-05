import Foundation
import CoreGraphics
import ImageIO
import Vision

let args = CommandLine.arguments
guard args.count > 1 else {
    FileHandle.standardError.write("Usage: ocr_vision <image>\n".data(using: .utf8)!)
    exit(2)
}
let url = URL(fileURLWithPath: args[1])
guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
      let cgImage = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
    FileHandle.standardError.write("Cannot load image: \(args[1])\n".data(using: .utf8)!)
    exit(3)
}
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["fr-FR", "en-US"]
request.usesLanguageCorrection = false
let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
do {
    try handler.perform([request])
    for obs in (request.results ?? []) {
        if let candidate = obs.topCandidates(1).first {
            print(candidate.string)
        }
    }
} catch {
    FileHandle.standardError.write("OCR error: \(error)\n".data(using: .utf8)!)
    exit(4)
}
