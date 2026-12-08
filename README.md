# Web Deployer

[Français](#fr) · [English](#en) · [Español](#es) · [简体中文](#zh)

Web Deployer lance une application Python sur votre ordinateur ou serveur et peut la rendre accessible sur le réseau. Le projet reste exécuté sur cette machine.

<a id="fr"></a>
## Français

[Installation](#fr-install) · [Utilisation](#fr-use) · [Réseau et sécurité](#fr-network) · [Mise à jour](#fr-update) · [Dépannage](#fr-help) · [Licence](#fr-license) · [English](#en) · [Español](#es) · [简体中文](#zh)

<a id="fr-install"></a>
### Installation

Prérequis requis : Python 3.10 ou plus récent avec Tkinter. Pour utiliser le proxy de la version avancée, installez aussi [Caddy v2](https://caddyserver.com/docs/install). Le tunnel exige [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/). Ces deux programmes sont installés séparément.

1. Placez `deploy.py` et le dossier `web_deploy/` à la racine de votre projet Python.
2. Ouvrez un terminal dans cette racine et lancez `python deploy.py` sous Windows ou `python3 deploy.py` sous Linux et macOS.
3. Choisissez **Version simple** ou **Version avancée** sur l'écran d'accueil.

```text
mon_projet/
├── app/
│   └── server.py
├── web_deploy/
└── deploy.py
```

La configuration enregistrée se trouve dans `web_deploy_config.json`, à la racine du projet. La version avancée conserve ses journaux dans `~/.web_deploy_kit/logs/`.

<a id="fr-use"></a>
### Utilisation

**Version simple.** Un scan local propose un fichier de démarrage, une commande Flask, FastAPI ou Django si le framework est reconnu, des ports disponibles et l'utilisation d'un environnement virtuel. Le scan lit les fichiers sans lancer le projet. Vérifiez les propositions dans **Réglages** avant de cliquer sur **Démarrer le serveur**. Le menu **Outils** permet de relancer le scan. Le proxy HTTP intégré peut être désactivé pour un usage local.

**Version avancée.** Les onglets **Application**, **Accès réseau** et **Journal** regroupent les réglages. Cette version propose Caddy, HTTPS, un tunnel Cloudflare temporaire, l'authentification Basic, le filtrage IP/CIDR, une limite de requêtes, un quota d'upload, la supervision et des diagnostics réseau. Le chemin de santé HTTP et le code attendu sont configurables. Utilisez **Arrêter** avant de quitter si un service tourne.

Quand l'option d'environnement virtuel est activée, le kit crée ou utilise `.venv/`, met à jour `pip`, puis installe `requirements.txt` ou le projet déclaré par `pyproject.toml` ou `setup.py`. La version simple propose cette option lorsque ces fichiers ou un venv existant sont détectés.

<a id="fr-network"></a>
### Réseau et sécurité

| Mode | Fonctionnement |
| --- | --- |
| Local uniquement | Le serveur écoute sur la machine, sans accès public du kit. |
| Proxy simple | Proxy HTTP intégré à Python. Pas de HTTPS ni de contrôles d'accès Caddy. |
| Proxy avancé | Caddy publie le serveur en HTTP ou en HTTPS avec un domaine. |
| Tunnel avancé | Cloudflare fournit une URL HTTPS temporaire via une connexion sortante. |
| Accès direct avancé | Le serveur écoute sur toutes les interfaces, sans protections Caddy. |

Avec un proxy public, redirigez le port WAN vers **le port public du proxy** sur le PC. En accès direct, redirigez-le vers **le port serveur**. Pour HTTPS automatique, le domaine doit pointer vers l'adresse publique et les ports TCP 80 et 443 doivent être accessibles. Le tunnel ne demande pas de redirection NAT. Une adresse derrière CGNAT peut empêcher l'accès direct par redirection de port.

La version simple expose le service en HTTP lorsqu'on active son proxy. Dans la version avancée, l'authentification Basic est proposée avec HTTPS ou avec le tunnel HTTPS. Avant de publier une application contenant des données privées, vérifiez ses propres contrôles d'accès. Le kit ne teste pas l'accessibilité depuis un réseau extérieur.

<a id="fr-update"></a>
### Mise à jour

Cliquez sur **Vérifier les mises à jour** à l'accueil ou sur **Projet → Mise à jour du kit** dans l'application. Le kit vérifie la branche `main` du [dépôt GitHub](https://github.com/LukeCOULON/web_deploy_kit), liste les fichiers différents et demande confirmation. Arrêtez les services avant l'installation, puis redémarrez l'interface. Une sauvegarde des fichiers remplacés est enregistrée dans `~/.web_deploy_kit/backups/`. La mise à jour conserve `web_deploy_config.json`, `.venv/` et les fichiers de votre application. Elle refuse une version publiée qui ne contient pas encore le module de mise à jour.

<a id="fr-help"></a>
### Dépannage et suppression

- **Aucun serveur détecté** — choisissez le fichier de démarrage dans **Réglages**. Vérifiez ensuite le module et les arguments proposés.
- **Port occupé** — choisissez un autre port ou arrêtez vous-même le programme qui l'utilise.
- **Accès local opérationnel, accès extérieur indisponible** — vérifiez le pare-feu, la règle NAT, l'adresse WAN et un éventuel CGNAT. Testez depuis un autre réseau.
- **Caddy ou cloudflared introuvable** — installez le programme correspondant ou configurez `WEB_DEPLOY_CADDY` ou `WEB_DEPLOY_CLOUDFLARED`.

Pour retirer le kit, arrêtez ses services, puis supprimez `deploy.py` et `web_deploy/`. Supprimez `web_deploy_config.json` seulement si vous ne souhaitez pas conserver les réglages. Vérifiez l'usage de `.venv/` par votre projet avant de le supprimer.

<a id="fr-license"></a>
### Licence

Le code du kit est fourni sous [licence MIT](LICENSE). Cette licence concerne les fichiers de ce dépôt. Caddy, cloudflared et les dépendances de votre application conservent leurs propres licences.

<a id="en"></a>
## English

[Install](#en-install) · [Use](#en-use) · [Network and security](#en-network) · [Update](#en-update) · [Troubleshooting](#en-help) · [License](#en-license) · [Français](#fr) · [Español](#es) · [简体中文](#zh)

<a id="en-install"></a>
### Install

You need Python 3.10 or newer with Tkinter. The advanced proxy also requires a separate [Caddy v2 installation](https://caddyserver.com/docs/install). The tunnel requires [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/).

1. Copy `deploy.py` and `web_deploy/` into your Python project's root directory.
2. Open a terminal there. Run `python deploy.py` on Windows or `python3 deploy.py` on Linux and macOS.
3. Select **Simple version** or **Advanced version** on the welcome screen.

```text
my_project/
├── app/
│   └── server.py
├── web_deploy/
└── deploy.py
```

Saved settings live in `web_deploy_config.json` at the project root. Advanced mode logs are stored in `~/.web_deploy_kit/logs/`. The interface labels are currently in French.

<a id="en-use"></a>
### Use

**Simple version.** A local scan suggests a startup file, a Flask, FastAPI or Django command when recognized, available ports, and whether to use a virtual environment. The scan reads files without running your application. Review the suggestions in **Réglages** before selecting **Démarrer le serveur**. Use **Outils** to run the scan again. You can disable the built-in HTTP proxy for local use.

**Advanced version.** The **Application**, **Accès réseau** and **Journal** tabs group the controls. This version offers Caddy, HTTPS, a temporary Cloudflare tunnel, Basic authentication, IP/CIDR filtering, request limits, an upload quota, monitoring and network diagnostics. You can configure the HTTP health path and expected status. Select **Arrêter** before closing an active service.

When enabled, the virtual environment option creates or reuses `.venv/`, upgrades `pip`, and installs dependencies from `requirements.txt` or the project defined by `pyproject.toml` or `setup.py`. The simple version suggests this option when it finds one of those files or an existing environment.

<a id="en-network"></a>
### Network and security

| Mode | Behavior |
| --- | --- |
| Local only | The server stays on the machine, without public access through the kit. |
| Simple proxy | Built-in Python HTTP proxy. No HTTPS or Caddy access controls. |
| Advanced proxy | Caddy serves the application over HTTP or domain-based HTTPS. |
| Advanced tunnel | Cloudflare provides a temporary HTTPS URL over an outbound connection. |
| Advanced direct access | The server listens on all interfaces, without Caddy protections. |

With a public proxy, forward the WAN port to **the proxy's public port** on the computer. With direct access, forward it to **the server port**. Automatic HTTPS needs a domain pointing to the public IP address and reachable TCP ports 80 and 443. The tunnel needs no NAT forwarding. CGNAT can prevent direct access through port forwarding.

The simple proxy serves HTTP. The advanced version offers Basic authentication with HTTPS or the HTTPS tunnel. Check your application's own access controls before exposing private data. The kit cannot verify reachability from an external network.

<a id="en-update"></a>
### Update

Select **Vérifier les mises à jour** on the welcome screen or **Projet → Mise à jour du kit** in the application. The kit checks the `main` branch of the [GitHub repository](https://github.com/LukeCOULON/web_deploy_kit), lists changed kit files and asks for confirmation. Stop active services first and restart the interface afterward. Replaced files are backed up in `~/.web_deploy_kit/backups/`. The update preserves `web_deploy_config.json`, `.venv/` and your application files. A published version without the updater module is rejected.

<a id="en-help"></a>
### Troubleshooting and removal

- **No server detected** — select the startup file under **Réglages** and check the suggested module and arguments.
- **Port in use** — choose another port or stop the other program yourself.
- **Local access works, external access fails** — check the firewall, NAT rule, WAN address and possible CGNAT. Test from another network.
- **Caddy or cloudflared missing** — install the program or set `WEB_DEPLOY_CADDY` or `WEB_DEPLOY_CLOUDFLARED`.

To remove the kit, stop its services and remove `deploy.py` and `web_deploy/`. Remove `web_deploy_config.json` only if you no longer need the settings. Check whether your project uses `.venv/` before deleting it.

<a id="en-license"></a>
### License

The kit's code is available under the [MIT License](LICENSE). The license covers files in this repository. Caddy, cloudflared and your application's dependencies keep their own licenses.

<a id="es"></a>
## Español

[Instalación](#es-install) · [Uso](#es-use) · [Red y seguridad](#es-network) · [Actualización](#es-update) · [Solución de problemas](#es-help) · [Licencia](#es-license) · [Français](#fr) · [English](#en) · [简体中文](#zh)

<a id="es-install"></a>
### Instalación

Necesitas Python 3.10 o posterior con Tkinter. El proxy de la versión avanzada también requiere instalar [Caddy v2](https://caddyserver.com/docs/install) por separado. El túnel requiere [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/).

1. Copia `deploy.py` y el directorio `web_deploy/` en la raíz de tu proyecto Python.
2. Abre una terminal en esa carpeta. Ejecuta `python deploy.py` en Windows o `python3 deploy.py` en Linux y macOS.
3. Elige **Versión simple** o **Versión avanzada** en la pantalla de inicio.

```text
mi_proyecto/
├── app/
│   └── server.py
├── web_deploy/
└── deploy.py
```

La configuración se guarda en `web_deploy_config.json`, en la raíz del proyecto. La versión avanzada guarda los registros en `~/.web_deploy_kit/logs/`. Los textos de la interfaz están en francés.

<a id="es-use"></a>
### Uso

**Versión simple.** Un análisis local propone un archivo de inicio, un comando para Flask, FastAPI o Django si reconoce el framework, puertos disponibles y el uso de un entorno virtual. El análisis lee los archivos sin ejecutar la aplicación. Revisa las propuestas en **Réglages** antes de pulsar **Démarrer le serveur**. Puedes repetir el análisis desde **Outils**. El proxy HTTP integrado se puede desactivar para uso local.

**Versión avanzada.** Las pestañas **Application**, **Accès réseau** y **Journal** reúnen las opciones. Esta versión ofrece Caddy, HTTPS, un túnel temporal de Cloudflare, autenticación Basic, filtrado IP/CIDR, límite de solicitudes, cuota de subida, supervisión y diagnóstico de red. Puedes configurar la ruta de comprobación HTTP y el código esperado. Pulsa **Arrêter** antes de cerrar un servicio activo.

Si activas el entorno virtual, el kit crea o reutiliza `.venv/`, actualiza `pip` e instala `requirements.txt` o el proyecto definido en `pyproject.toml` o `setup.py`. La versión simple propone esta opción cuando encuentra alguno de esos archivos o un entorno existente.

<a id="es-network"></a>
### Red y seguridad

| Modo | Funcionamiento |
| --- | --- |
| Solo local | El servidor permanece en el equipo, sin acceso público a través del kit. |
| Proxy simple | Proxy HTTP integrado en Python. Sin HTTPS ni controles de acceso de Caddy. |
| Proxy avanzado | Caddy publica la aplicación por HTTP o HTTPS con un dominio. |
| Túnel avanzado | Cloudflare proporciona una URL HTTPS temporal mediante una conexión saliente. |
| Acceso directo avanzado | El servidor escucha en todas las interfaces, sin protecciones de Caddy. |

Con un proxy público, redirige el puerto WAN al **puerto público del proxy** en el equipo. Con acceso directo, redirígelo al **puerto del servidor**. HTTPS automático requiere un dominio que apunte a la IP pública y los puertos TCP 80 y 443 accesibles. El túnel no necesita redirección NAT. CGNAT puede impedir el acceso directo mediante redirección de puertos.

El proxy simple utiliza HTTP. La versión avanzada ofrece autenticación Basic con HTTPS o con el túnel HTTPS. Revisa los controles de acceso de tu aplicación antes de publicar datos privados. El kit no comprueba el acceso desde una red externa.

<a id="es-update"></a>
### Actualización

Pulsa **Vérifier les mises à jour** en el inicio o **Projet → Mise à jour du kit** en la aplicación. El kit consulta la rama `main` del [repositorio de GitHub](https://github.com/LukeCOULON/web_deploy_kit), muestra los archivos diferentes y pide confirmación. Detén los servicios antes de instalar y reinicia la interfaz después. Los archivos sustituidos se guardan en `~/.web_deploy_kit/backups/`. Se conservan `web_deploy_config.json`, `.venv/` y los archivos de tu aplicación. Se rechaza una versión publicada que aún no incluya el módulo de actualización.

<a id="es-help"></a>
### Solución de problemas y eliminación

- **No se detecta el servidor** — selecciona el archivo de inicio en **Réglages** y revisa el módulo y los argumentos propuestos.
- **Puerto ocupado** — elige otro puerto o detén tú mismo el programa que lo utiliza.
- **Funciona localmente, pero no desde fuera** — revisa el cortafuegos, la regla NAT, la dirección WAN y CGNAT. Prueba desde otra red.
- **Falta Caddy o cloudflared** — instala el programa o configura `WEB_DEPLOY_CADDY` o `WEB_DEPLOY_CLOUDFLARED`.

Para eliminar el kit, detén sus servicios y borra `deploy.py` y `web_deploy/`. Borra `web_deploy_config.json` solo si no necesitas conservar la configuración. Comprueba si tu proyecto utiliza `.venv/` antes de eliminarlo.

<a id="es-license"></a>
### Licencia

El código del kit se distribuye bajo la [licencia MIT](LICENSE). La licencia cubre los archivos de este repositorio. Caddy, cloudflared y las dependencias de tu aplicación mantienen sus propias licencias.

<a id="zh"></a>
## 简体中文

[安装](#zh-install) · [使用](#zh-use) · [网络与安全](#zh-network) · [更新](#zh-update) · [故障排查](#zh-help) · [许可证](#zh-license) · [Français](#fr) · [English](#en) · [Español](#es)

<a id="zh-install"></a>
### 安装

需要 Python 3.10 或更新版本，并安装 Tkinter。高级版代理还需要单独安装 [Caddy v2](https://caddyserver.com/docs/install)。隧道功能需要安装 [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/)。

1. 将 `deploy.py` 和 `web_deploy/` 文件夹放在 Python 项目的根目录。
2. 在项目根目录打开终端。Windows 运行 `python deploy.py`，Linux 和 macOS 运行 `python3 deploy.py`。
3. 在欢迎界面选择**简易版**或**高级版**。

```text
我的项目/
├── app/
│   └── server.py
├── web_deploy/
└── deploy.py
```

设置保存在项目根目录的 `web_deploy_config.json`。高级版日志保存在 `~/.web_deploy_kit/logs/`。界面上的文字目前为法语。

<a id="zh-use"></a>
### 使用

**简易版。** 本地扫描会建议启动文件、识别出的 Flask、FastAPI 或 Django 启动命令、可用端口，以及是否使用虚拟环境。扫描只读取文件，不会运行项目代码。点击**Démarrer le serveur**前，请在**Réglages**中检查建议。可以通过**Outils**菜单重新扫描。只需本地访问时，可以关闭内置 HTTP 代理。

**高级版。** **Application**、**Accès réseau**和**Journal**标签页集中管理设置。高级版提供 Caddy、HTTPS、临时 Cloudflare 隧道、Basic 身份验证、IP/CIDR 过滤、请求频率限制、上传配额、运行监控和网络诊断。可以设置 HTTP 健康检查路径和预期状态码。关闭运行中的服务前请点击**Arrêter**。

启用虚拟环境选项后，工具会创建或复用 `.venv/`，更新 `pip`，并安装 `requirements.txt` 中的依赖，或安装由 `pyproject.toml`、`setup.py` 定义的项目。简易版发现这些文件或已有虚拟环境时会建议启用该选项。

<a id="zh-network"></a>
### 网络与安全

| 模式 | 工作方式 |
| --- | --- |
| 仅本地 | 服务器留在本机，工具不提供公网访问。 |
| 简易代理 | Python 内置 HTTP 代理，不提供 HTTPS 或 Caddy 访问控制。 |
| 高级代理 | Caddy 通过 HTTP 或使用域名的 HTTPS 发布应用。 |
| 高级隧道 | Cloudflare 通过出站连接提供临时 HTTPS 地址。 |
| 高级直连 | 服务器监听所有网络接口，不受 Caddy 保护。 |

使用公网代理时，将路由器的 WAN 端口转发到电脑上的**代理公网端口**。使用直连时，转发到**服务器端口**。自动 HTTPS 要求域名指向公网 IP，且 TCP 80 和 443 端口可从互联网访问。隧道无需设置 NAT 端口转发。CGNAT 可能导致端口转发无法提供直连访问。

简易代理使用 HTTP。高级版可在 HTTPS 或 HTTPS 隧道模式下启用 Basic 身份验证。公开含有私人数据的应用前，请检查应用自身的访问控制。工具无法从外部网络验证服务是否可达。

<a id="zh-update"></a>
### 更新

在欢迎界面点击**Vérifier les mises à jour**，或在应用中选择**Projet → Mise à jour du kit**。工具会检查 [GitHub 仓库](https://github.com/LukeCOULON/web_deploy_kit)的 `main` 分支，列出不同的文件并请求确认。安装前先停止服务，安装后重新启动界面。被替换的文件会备份到 `~/.web_deploy_kit/backups/`。更新会保留 `web_deploy_config.json`、`.venv/` 和应用文件。如果仓库发布的版本尚不包含更新模块，安装会被拒绝。

<a id="zh-help"></a>
### 故障排查与卸载

- **未检测到服务器** — 在**Réglages**中选择启动文件，并检查建议的模块和参数。
- **端口已被占用** — 选择其他端口，或自行停止占用端口的程序。
- **本地可访问，外网不可访问** — 检查防火墙、NAT 规则、WAN 地址和可能存在的 CGNAT，并从其他网络测试。
- **找不到 Caddy 或 cloudflared** — 安装对应程序，或设置 `WEB_DEPLOY_CADDY` 或 `WEB_DEPLOY_CLOUDFLARED`。

卸载时，先停止工具启动的服务，再删除 `deploy.py` 和 `web_deploy/`。只有不再需要设置时才删除 `web_deploy_config.json`。删除 `.venv/` 前，请确认项目没有继续使用它。

<a id="zh-license"></a>
### 许可证

本工具包代码采用 [MIT 许可证](LICENSE)。该许可证适用于此仓库中的文件。Caddy、cloudflared 和应用的依赖各自遵循其原有许可证。
