import Foundation
import AppKit
import PDFKit
import Vision

// OCR a scanned PDF into JSONL. Usage:
// swift ocr_pdf.swift input.pdf output.jsonl [startPage] [endPage]

let args = CommandLine.arguments
guard args.count >= 3 else {
    fputs("Usage: ocr_pdf.swift input.pdf output.jsonl [startPage] [endPage]\n", stderr)
    exit(2)
}

let inputURL = URL(fileURLWithPath: args[1])
let outputURL = URL(fileURLWithPath: args[2])
let startPage = max(1, Int(args.count > 3 ? args[3] : "1") ?? 1)
let endPageArg = Int(args.count > 4 ? args[4] : "0") ?? 0

guard let document = PDFDocument(url: inputURL) else {
    fputs("Could not open PDF\n", stderr)
    exit(1)
}

let pageCount = document.pageCount
let endPage = min(pageCount, endPageArg > 0 ? endPageArg : pageCount)
let handle = FileHandle.standardOutput
FileManager.default.createFile(atPath: outputURL.path, contents: nil)
guard let output = try? FileHandle(forWritingTo: outputURL) else {
    fputs("Could not open output file\n", stderr)
    exit(1)
}

func jsonLine(_ value: [String: Any]) -> Data {
    let data = try! JSONSerialization.data(withJSONObject: value, options: [])
    return data + Data([0x0a])
}

for pageNumber in startPage...endPage {
    autoreleasepool {
        guard let page = document.page(at: pageNumber - 1) else { return }
        let targetSize = CGSize(width: 1800, height: 2600)
        let image = page.thumbnail(of: targetSize, for: .mediaBox)
        guard let cgImage = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
            output.write(jsonLine(["page": pageNumber, "text": "", "error": "render_failed"]))
            return
        }

        let request = VNRecognizeTextRequest()
        request.recognitionLevel = .accurate
        request.usesLanguageCorrection = true
        request.recognitionLanguages = ["zh-Hans", "en-US"]
        request.minimumTextHeight = 0.008

        do {
            try VNImageRequestHandler(cgImage: cgImage, options: [:]).perform([request])
            let observations = request.results ?? []
            let lines = observations.compactMap { observation in
                observation.topCandidates(1).first?.string
            }
            let text = lines.joined(separator: "\n")
            output.write(jsonLine(["page": pageNumber, "text": text]))
            if pageNumber % 10 == 0 || pageNumber == endPage {
                fputs("OCR page \(pageNumber)/\(endPage)\n", stderr)
            }
        } catch {
            output.write(jsonLine(["page": pageNumber, "text": "", "error": String(describing: error)]))
        }
    }
}

try? output.close()
