class Estacion {
  final int id;
  final String nombre;
  final String ubicacion;
  // Este campo es CRUCIAL para el reto de los colores (Paso 4 del PDF)
  final double ultimaLectura; 

  Estacion({
    required this.id,
    required this.nombre,
    required this.ubicacion,
    this.ultimaLectura = 0.0,
  });

  // Factory para convertir el JSON que viene de tu FastAPI (Python) a objeto Dart
  factory Estacion.fromJson(Map<String, dynamic> json) {
    return Estacion(
      id: json['id'],
      nombre: json['nombre'],
      ubicacion: json['ubicacion'],
      // Nos aseguramos de capturar el valor para la lógica de Alerta Temprana
      ultimaLectura: (json['ultima_lectura'] ?? 0.0).toDouble(), 
    );
  }

  // Útil si necesitas enviar datos al backend en el futuro
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'nombre': nombre,
      'ubicacion': ubicacion,
    };
  }
}