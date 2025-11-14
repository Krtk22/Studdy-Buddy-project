import 'dart:convert';
import 'dart:html' as html;
import 'package:http/http.dart' as http;

class ApiService {
  static const String baseUrl = 'http://localhost:5000';

  Future<Map<String, dynamic>> uploadPdf(html.File file) async {
    // Create a MultipartRequest, not just http.post
    var uri = Uri.parse('$baseUrl/upload');
    var request = http.MultipartRequest('POST', uri);

  // Read file as bytes
    final reader = html.FileReader();
    reader.readAsArrayBuffer(file);
    await reader.onLoad.first;
    final bytes = reader.result as List<int>;

    // Attach file with correct field name 'file'
    request.files.add(http.MultipartFile.fromBytes('file', bytes, filename: file.name));

    // Send request
    final response = await request.send();

    // Get response string
    final responseString = await response.stream.bytesToString();

    if (response.statusCode == 200) {
        return json.decode(responseString);
    } else {
        throw Exception('Failed to upload file: ${response.statusCode} - $responseString');
    }
  }


  Future<Map<String, dynamic>> askQuestion(String docId, String question) async {
    var response = await http.post(
      Uri.parse('$baseUrl/ask'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode({'doc_id': docId, 'question': question}),
    );
    return json.decode(response.body);
  }
}
