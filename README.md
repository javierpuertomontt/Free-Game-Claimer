# Free Game Claimer Private

Extensión personal para Chrome basada en Free Game Claimer 4.1.5 de [spin311](https://github.com/spin311/epic-free-games-claim), revisión `3d091e15d45e86c1a1fd8fbde9404b7973c8d21b`. Código original y modificaciones bajo GPL-3.0; ver [LICENSE](LICENSE).

## Funcionalidad conservada

- Epic Games, Steam, GOG, IndieGala y Prime Gaming, incluidas las opciones originales de canje.
- Consultas programadas, reclamación manual, sesión existente del navegador e interfaz en español.
- Diagnósticos visibles únicamente dentro de la extensión.

## Cambios de privacidad (11 de diciembre de 2026)

- Sin página automática del autor al instalar ni al desinstalar; no se guarda la fecha de instalación para ese fin.
- Sin enlaces de donaciones, valoraciones ni reportes externos en la interfaz.
- Sin envío de diagnósticos mediante URL a GitHub.
- Bienvenida, novedades, contador e historial de actividad se mantienen locales.
- Compilación desde este repositorio, sin actualización automática del autor.

## Instalación

1. En [Actions](https://github.com/javierpuertomontt/Free-Game-Claimer/actions), abrir una ejecución exitosa de **Build private Chrome extension**.
2. Descargar el artefacto **Free-Game-Claimer-Private-Chrome** y extraerlo.
3. Abrir `chrome://extensions`, activar modo desarrollador y cargar la carpeta extraída que contiene manifest.json.

No instalar si la compilación o las comprobaciones fallan. Para actualizar, reemplazar el contenido de la misma carpeta y recargar la extensión en Chrome.

## Compilar localmente

Con Node.js 22:

```sh
cd wxt-dev-wxt
npm ci --ignore-scripts
npx --no-install wxt prepare
npm run compile
npm test
npm run build
cd ..
python3 scripts/prepare_private.py --verify
```

Salida: `wxt-dev-wxt/dist/chrome-mv3`.

## Límites de seguridad

Se mantienen los permisos originales necesarios para los distintos flujos; todavía no se ha demostrado que todos sean imprescindibles. La comprobación de compilación detecta algunos destinos y permisos no deseados, pero no sustituye una auditoría de tráfico en Chrome, un análisis completo de dependencias ni una prueba con las tiendas reales. No se ha añadido aún una validación universal del importe final en todas las tiendas. Revisa permisos y utiliza un perfil de Chrome dedicado si deseas aislar tus sesiones. Las tiendas y sus CDN reciben las conexiones que exige el funcionamiento.

No sincronizar automáticamente con el repositorio original: revisar cada actualización antes de incorporarla.
