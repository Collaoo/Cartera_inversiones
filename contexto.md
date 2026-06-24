# SOLICITUD: Implementar arquitectura de gestión de cartera de inversiones

## CONTEXTO
Necesito desarrollar un sistema de gestión automática de cartera de inversiones con las siguientes características:
- Horizonte de inversión: 10 años
- Objetivo principal: compra de vivienda
- Distribución target: 36% Tech | 14% China | 30% ETF | 10% Renta fija
- Plataforma principal: Interactive Brokers
- Tecnología: Python + Google Sheets
- Ubicación: Chile (CLP/USD)

## ARQUITECTURA GENERAL

### CAPA 1: HERRAMIENTA PRINCIPAL

**Interactive Brokers (IB)**
- Funciones: Broker, API, Ejecución de órdenes, Gestión de efectivo
- Descripción: Cuenta única que centraliza todas las inversiones globales
- Acceso: Web, API, Terminal, Móvil
- Propósito: Punto único de verdad para todas las transacciones

### CAPA 2: TU FLUJO DE TRABAJO (3 Niveles)

#### Nivel 1: AUTOMÁTICO
- Qué hace: Transferencias mensuales (Banco → IB)
- Configuración: Automática USD/CLP
- Intervención humana: 0 minutos
- Frecuencia: 1x mes
- Setup: Configurar una sola vez en tu banco

#### Nivel 2: SEMI-AUTOMÁTICO
- Qué hace: Script Python ejecuta rebalanceo mensual
- Lógica: 
  * Conecta a IB API
  * Obtiene posiciones actuales
  * Calcula % real vs target
  * Si desviación > 5%, genera órdenes de compra
  * Monitorea y notifica
- Intervención humana: 5-10 minutos (revisar reporte)
- Frecuencia: 1x mes (automático)
- Decisión: Conservative (solo preview) o Agresiva (ejecuta automático)

#### Nivel 3: MANUAL
- Qué hace: Revisiones trimestrales (Mar, Jun, Sep, Dic)
- Lógica:
  * Abres Google Sheets
  * Revisas gráficos y distribución
  * Si hay cambios necesarios, colocas órdenes manuales en IB
  * Si todo OK, no haces nada
- Intervención humana: 15-20 minutos (reflexión estratégica)
- Frecuencia: 1x trimestre

### CAPA 3: MÁQUINA LOCAL (Tu Laptop)

#### Componente A: Python Script
- Ubicación: Tu máquina (Mac, Windows, Linux)
- Nombre sugerido: `portfolio_sync.py`
- Funciones:
  * Connect to IB API using credentials
  * Fetch current positions from broker
  * Calculate actual % vs target allocation
  * Generate buy/sell orders if deviation > 5%
  * Save transaction data to Google Sheets
  * Send email notification with summary
- Triggers: Cron (Mac/Linux) o Task Scheduler (Windows)
- Schedule: Primer día del mes a las 8:00 AM
- Output: Reporte en email + datos en Sheets

#### Componente B: Google Sheets Dashboard
- Estructura: Múltiples hojas especializadas
- Hoja 1 - Resumen:
  * Valor cartera total
  * Ganancia/Pérdida
  * Distribución actual vs target (con gráfico donut)
  * Próximo rebalanceo recomendado
  * Alertas visuales
- Hoja 2 - Posiciones Detalladas:
  * Tabla: Símbolo | Acciones | Precio | Valor | % Cartera | Categoría
  * Fórmulas automáticas: =Acciones × Precio
  * % Cartera: =Valor / Total
- Hoja 3 - Histórico Mensual:
  * Timeline: Fecha | Valor Total | Tech % | China % | ETF % | Fija % | Ganancia
  * Gráfico de línea: Evolución valor en 12 meses
- Hoja 4 - Órdenes Ejecutadas:
  * Log: Fecha | Tipo (BUY/SELL) | Símbolo | Acciones | Precio | Valor | Razón
  * Historial completo de transacciones
- Actualización: Script Python escribe automáticamente vía API
- Acceso: Desde cualquier dispositivo (móvil, tablet, PC)

### CAPA 4: HERRAMIENTAS COMPLEMENTARIAS (OPCIONAL)

#### Sharesight
- Propósito: Tracking automático de impuestos
- Funcionalidades:
  * Conexión automática a IB
  * Cálculo de capital gains
  * Tracking de costo promedio
  * Reportes para Hacienda Chile
  * Clasificación por tipo de ingreso
- Costo: USD 10-20/mes
- Alternativa: Tracking manual en Excel (gratis pero tedioso)

#### Email Alerts
- Plataforma: Gmail + Python (gratis)
- Notificaciones automáticas:
  * "Rebalanceo completado: BUY 50 BABA, SELL 10 NVDA"
  * "Desvío detectado: Tech 38% (Target 36%), acción en 2 semanas"
  * "Transferencia procesada: +$5,000"
  * "Error conexión: Script no pudo conectar, revisar manualmente"
- Setup: 1x (Gmail App Password)
- Trigger: Automático cuando script ejecuta

## FLUJO DE DATOS MENSUAL

**Primer día del mes (8:00 AM):**
1. Cron dispara script Python automáticamente
2. Script conecta a IB API usando credenciales
3. Obtiene todas las posiciones actuales (símbolo, acciones, valor)
4. Obtiene saldo en efectivo disponible
5. Calcula valor total cartera
6. Calcula % actual de cada categoría
7. Compara con target (36/14/30/10)
8. Si max deviation > 5%:
   - Genera órdenes específicas de compra/venta
   - Ejecuta (opción agresiva) o solo notifica (opción conservative)
   - Registra en histórico
9. Escribe datos en Google Sheets:
   - Actualiza Hoja 1 (Resumen): valores, gráficos
   - Actualiza Hoja 2 (Posiciones): lista completa
   - Actualiza Hoja 3 (Histórico): nueva fila con datos
   - Actualiza Hoja 4 (Órdenes): nuevas transacciones
10. Envía email con resumen a tu correo
11. Desconecta de IB

**Tu recepción (8:05 AM):**
- Recibe email con resumen de rebalanceo
- Puedes acceder a Google Sheets desde móvil
- Ves dashboard actualizado en tiempo real
- Tiempo para revisar: 5-10 minutos

**Durante el mes:**
- Revisión trimestral (Mar, Jun, Sep, Dic): 15-20 minutos
- Accedes a Google Sheets
- Revisas gráficos y tendencias
- Decides si necesitas ajustes manuales
- Si SÍ: colocas órdenes manuales en IB
- Si NO: cierras y esperas próximo mes

## RESULTADO ESPERADO

**Inversión de tiempo:**
- Setup inicial: 4 semanas
- Mantenimiento mensual: 30 minutos (5 min lectura + 25 min trimestral)

**Resultados:**
- Cartera siempre balanceada en 36% Tech | 14% China | 30% ETF | 10% Renta fija
- Rebalanceo automático sin intervención manual
- Tracking completo de todas las transacciones
- Histórico de precios y performance
- Impuestos organizados automáticamente
- Dashboard visual en Google Sheets accesible desde móvil
- Notificaciones automáticas por email
- Sin sorpresas de impuestos

## TECNOLOGÍAS REQUERIDAS

**Externas:**
- Interactive Brokers (broker)
- Google Sheets (dashboard)
- Gmail (notificaciones)
- Sharesight (opcional, impuestos)

**Locales:**
- Python 3.10+
- Librerías: ib-insync, gspread, google-auth-oauthlib, smtplib

**Configuración:**
- Cron (Mac/Linux) o Task Scheduler (Windows)
- Credenciales IB API
- OAuth2 Google Sheets
- App Password Gmail

## ESPECIFICACIONES TÉCNICAS

**Variables Configurables:**
PORTFOLIO_TARGET = {

'tech': 0.36,

'china': 0.14,

'etf': 0.30,

'fixed': 0.10

}
REBALANCE_THRESHOLD = 0.05  # 5%
TECH_SYMBOLS = ['NVDA', 'MSFT', 'GOOGL', 'PALANTIR', ...]

CHINA_SYMBOLS = ['BABA', 'TCEHY', 'BYD', ...]

ETF_SYMBOLS = ['QQQ', 'VTI', 'VGV', ...]

FIXED_SYMBOLS = ['LETRAS', 'BOND_ETF', ...]
IB_ACCOUNT_ID = 'U12345678'

IB_CLIENT_ID = 1

IB_HOST = '127.0.0.1'

IB_PORT = 7497
GSHEET_NAME = 'Mi Cartera IB'

GSHEET_CREDENTIALS = 'credentials.json'
GMAIL_SENDER = 'tu_email@gmail.com'

GMAIL_PASSWORD = 'app_password_16_chars'

GMAIL_RECIPIENT = 'tu_email@gmail.com'