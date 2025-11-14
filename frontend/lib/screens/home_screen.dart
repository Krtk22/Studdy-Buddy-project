import 'package:flutter/material.dart';
import 'dart:html' as html;
import '../services/api_service.dart';

class HomeScreen extends StatefulWidget {
  @override
  _HomeScreenState createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final ApiService _apiService = ApiService();
  String? _docId;
  String? _summary;
  bool _isLoading = false;
  TextEditingController _questionController = TextEditingController();
  String? _answer;

  void _uploadFile() async {
    html.FileUploadInputElement uploadInput = html.FileUploadInputElement();
    uploadInput.accept = '.pdf';
    uploadInput.click();

    uploadInput.onChange.listen((event) async {
      final files = uploadInput.files;
      if (files!.isEmpty) return;

      setState(() => _isLoading = true);

      try {
        var result = await _apiService.uploadPdf(files[0]);
        setState(() {
          _docId = result['doc_id'];
          _summary = result['summary'];
          _isLoading = false;
        });
      } catch (e) {
        setState(() => _isLoading = false);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e')),
        );
      }
    });
  }

  void _askQuestion() async {
    if (_docId == null || _questionController.text.isEmpty) return;

    setState(() => _isLoading = true);

    try {
      var result = await _apiService.askQuestion(_docId!, _questionController.text);
      setState(() {
        _answer = result['answer'];
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Studdy-Buddy')),
      body: Center(
        child: Container(
          padding: EdgeInsets.all(32),
          constraints: BoxConstraints(maxWidth: 800),
          child: Column(
            children: [
              ElevatedButton.icon(
                onPressed: _uploadFile,
                icon: Icon(Icons.upload_file),
                label: Text('Upload PDF'),
              ),
              SizedBox(height: 20),
              if (_isLoading) CircularProgressIndicator(),
              if (_summary != null) ...[
                Text('Summary:', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
                SizedBox(height: 10),
                Text(_summary!),
                SizedBox(height: 30),
                TextField(
                  controller: _questionController,
                  decoration: InputDecoration(
                    labelText: 'Ask a question',
                    border: OutlineInputBorder(),
                  ),
                ),
                SizedBox(height: 10),
                ElevatedButton(
                  onPressed: _askQuestion,
                  child: Text('Ask'),
                ),
              ],
              if (_answer != null) ...[
                SizedBox(height: 20),
                Text('Answer:', style: TextStyle(fontWeight: FontWeight.bold)),
                Text(_answer!),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
