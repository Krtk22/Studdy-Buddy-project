import 'package:flutter/material.dart';
import 'screens/home_screen.dart';

void main() {
  runApp(StuddyBuddyApp());
}

class StuddyBuddyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Studdy-Buddy',
      theme: ThemeData(
        primarySwatch: Colors.blue,
      ),
      home: HomeScreen(),
    );
  }
}
