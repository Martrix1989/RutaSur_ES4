# Registro del uso de inteligencia artificial

**Herramienta:** ChatGPT.

1. **README.md:** se solicitó apoyo para redactar la documentación y los pasos de instalación y ejecución.
2. **Validación de la rúbrica:** se solicitó comparar el proyecto con la guía y escala de apreciación de ES4 e identificar requisitos pendientes.
3. **Postman:** se solicitó la creación de colecciones para realizar consultas a la API y verificar los endpoints, el CRUD y las reglas de negocio; se generó una colección JSON.
4. **Router:** se recomendó `SimpleRouter` porque genera las rutas a partir de los ViewSet, reduce la repetición de código y conserva las URL requeridas.

## Investigación

- **JWT (JSON Web Token):** mecanismo de autenticación por tokens, que permite identificar al usuario en las solicitudes. Se investigaron tokens de acceso y renovación. No se implementa en esta versión.
- **PATCH:** método HTTP para modificar parte de un recurso. Se investigó su diferencia con PUT, que se utiliza aquí para enviar la representación editable completa. No se implementa en esta versión.

Por indicación del estudiante acerca del alcance comunicado por el profesor, ambas tecnologías quedaron únicamente como investigación. Se mantuvo autenticación básica y por sesión, y se utiliza PUT para actualizar. La guía escrita sí menciona JWT y PATCH;

La IA también apoyó la generación inicial y adaptación del código al proyecto de referencia. Los resultados funcionales deben comprobarse localmente; no se registran pruebas no ejecutadas como aprobadas.
