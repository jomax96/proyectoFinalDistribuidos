# Guía para Subir el Proyecto a GitHub

## Paso 1: Configurar Git (si no lo has hecho)

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu.email@example.com"
```

O solo para este repositorio:

```bash
git config user.name "Tu Nombre"
git config user.email "tu.email@example.com"
```

## Paso 2: Inicializar el Repositorio (si no lo has hecho)

```bash
git init
```

## Paso 3: Agregar Todos los Archivos del Proyecto

```bash
git add .
```

## Paso 4: Hacer el Commit Inicial

```bash
git commit -m "Initial commit: Sistema de Reservas de Restaurante - Proyecto Final Sistemas Distribuidos"
```

## Paso 5: Crear Repositorio en GitHub

1. Ve a https://github.com
2. Haz clic en "New repository"
3. Nombre del repositorio: `proyecto-final-sistemas-distribuidos` (o el nombre que prefieras)
4. Descripción: "Sistema de Reservas de Restaurante - Proyecto Final Sistemas Distribuidos"
5. Selecciona "Private" o "Public" según prefieras
6. **NO** marques "Initialize with README" (ya tenemos archivos)
7. Haz clic en "Create repository"

## Paso 6: Conectar el Repositorio Local con GitHub

GitHub te mostrará comandos similares a estos. Copia la URL de tu repositorio y ejecuta:

```bash
# Reemplaza USERNAME y REPO_NAME con tus valores
git remote add origin https://github.com/USERNAME/REPO_NAME.git

# O si usas SSH:
git remote add origin git@github.com:USERNAME/REPO_NAME.git
```

## Paso 7: Subir el Código

```bash
# Cambiar a branch main (si no estás ahí)
git branch -M main

# Subir código a GitHub
git push -u origin main
```

Si te pide autenticación:
- Si usas HTTPS: necesitarás un Personal Access Token
- Si usas SSH: asegúrate de tener tu clave SSH configurada

## Comandos Útiles

### Ver estado del repositorio
```bash
git status
```

### Ver commits
```bash
git log --oneline
```

### Ver remoto configurado
```bash
git remote -v
```

### Si necesitas hacer cambios y subirlos después
```bash
# Hacer cambios en archivos...
git add .
git commit -m "Descripción de los cambios"
git push
```

## Solución de Problemas

### Si tienes archivos que no deberían estar en el repo
Edita el archivo `.gitignore` y luego:

```bash
git rm --cached -r .cursor .m2 AppData
git commit -m "Remove system files from repo"
```

### Si el repositorio ya existe en GitHub con archivos
```bash
git pull origin main --allow-unrelated-histories
# Resolver conflictos si los hay
git push -u origin main
```

