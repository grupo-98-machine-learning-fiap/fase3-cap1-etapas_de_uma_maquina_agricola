/* ESP32 HTTP IoT Server Example for Wokwi.com

  https://wokwi.com/arduino/projects/320964045035274834

  When running it on Wokwi for VSCode, you can connect to the 
  simulated ESP32 server by opening http://localhost:8180
  in your browser. This is configured by wokwi.toml.
*/

#include <WiFi.h>
#include <WiFiClient.h>
#include <WebServer.h>
#include <uri/UriBraces.h>
#include <DHT.h>
#include <HTTPClient.h>

#define WIFI_SSID "Wokwi-GUEST"
#define WIFI_PASSWORD ""
// Defining the WiFi channel speeds up the connection:
#define WIFI_CHANNEL 6
#define DHTPIN     4
#define DHTTYPE    DHT22
#define LDR_PIN    34
#define BTN_N      18
#define BTN_P      19
#define BTN_K      21
#define RELAY_PIN  23
#define LED_PIN    2

#define UMIDADE_SECA   40.0f
#define PH_MIN          5.5f
#define PH_MAX          6.5f
#define NUTRIENTES_MIN  2

#define DEBOUNCE_MS   50UL
#define LEITURA_MS  15000UL

WebServer server(80);
DHT dht(DHTPIN, DHTTYPE);

struct Botao {
  uint8_t       pino;
  const char*   nome;
  bool          ativo;
  bool          leituraAnterior;
  bool          confirmado;
  unsigned long tDebounce;
};

Botao npk[3] = {
  { BTN_N, "N", false, true, true, 0 },
  { BTN_P, "P", false, true, true, 0 },
  { BTN_K, "K", false, true, true, 0 }
};

void atualizarBotoes();
float adcParaPH(int adc);
void setIrrigacao(bool ligar);
void cicloIrrigacao();

const int LED1 = 26;
const int LED2 = 27;

bool led1State = false;
bool led2State = false;

void sendHtml() {
  String response = R"(
    <!DOCTYPE html><html>
      <head>
        <title>ESP32 Web Server Demo</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
          html { font-family: sans-serif; text-align: center; }
          body { display: inline-flex; flex-direction: column; }
          h1 { margin-bottom: 1.2em; } 
          h2 { margin: 0; }
          div { display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: auto auto; grid-auto-flow: column; grid-gap: 1em; }
          .btn { background-color: #5B5; border: none; color: #fff; padding: 0.5em 1em;
                 font-size: 2em; text-decoration: none }
          .btn.OFF { background-color: #333; }
        </style>
      </head>
            
      <body>
        <h1>ESP32 Web Server</h1>

        <div>
          <h2>LED 1</h2>
          <a href="/toggle/1" class="btn LED1_TEXT">LED1_TEXT</a>
          <h2>LED 2</h2>
          <a href="/toggle/2" class="btn LED2_TEXT">LED2_TEXT</a>
        </div>
      </body>
    </html>
  )";
  response.replace("LED1_TEXT", led1State ? "ON" : "OFF");
  response.replace("LED2_TEXT", led2State ? "ON" : "OFF");
  server.send(200, "text/html", response);
}

String serverName = "http://192.168.2.173:8000";

void setup(void) {
  Serial.begin(115200);

  dht.begin();
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD, WIFI_CHANNEL);

  pinMode(LED1, OUTPUT);
  pinMode(LED2, OUTPUT);


  pinMode(BTN_N,     INPUT_PULLUP);
  pinMode(BTN_P,     INPUT_PULLUP);
  pinMode(BTN_K,     INPUT_PULLUP);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(LED_PIN,   OUTPUT);

  digitalWrite(RELAY_PIN, LOW);
  digitalWrite(LED_PIN,   LOW);

  Serial.print("Connecting to WiFi ");
  Serial.print(WIFI_SSID);
  // Wait for connection
  while (WiFi.status() != WL_CONNECTED) {
    delay(100);
    Serial.print(".");
  }
  Serial.println(" Connected!");

  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());

  server.on("/", sendHtml);

  server.on(UriBraces("/toggle/{}"), []() {
    String led = server.pathArg(0);
    Serial.print("Toggle LED #");
    Serial.println(led);

    switch (led.toInt()) {
      case 1:
        led1State = !led1State;
        digitalWrite(LED1, led1State);
        break;
      case 2:
        led2State = !led2State;
        digitalWrite(LED2, led2State);
        break;
    }

    sendHtml();

    Serial.println("\n=== Irrigacao Inteligente - Cafe IoT ===");
    Serial.println("Clique nos botoes para ativar/desativar.");
    Serial.println();
  });

  server.begin();
  Serial.println("HTTP server started");
}

void loop(void) {
  server.handleClient();
  atualizarBotoes();

  static unsigned long tUltimoTelemetria = 0;
  if (millis() - tUltimoTelemetria >= LEITURA_MS) {
    tUltimoTelemetria = millis();

    if (WiFi.status() == WL_CONNECTED) {
      HTTPClient http;
      http.begin(serverName + "/api/sensores/telemetria");
      http.addHeader("Content-Type", "application/json");

      String jsonData = "{";
      jsonData += "\"temperatura\":" + String(dht.readTemperature(), 1) + ",";
      jsonData += "\"umidade\":" + String(dht.readHumidity(), 1) + ",";
      jsonData += "\"ph_solo\":" + String(adcParaPH(analogRead(LDR_PIN)), 2) + ",";
      jsonData += "\"botao_n\":" + String(npk[0].ativo ? 1 : 0) + ",";
      jsonData += "\"botao_p\":" + String(npk[1].ativo ? 1 : 0) + ",";
      jsonData += "\"botao_k\":" + String(npk[2].ativo ? 1 : 0) + ",";
      jsonData += "\"rele_bomba\":" + String(digitalRead(RELAY_PIN) == HIGH ? 1 : 0);
      jsonData += "}";

      int httpResponseCode = http.POST(jsonData);

      if (httpResponseCode > 0) {
        Serial.printf("[HTTP] POST... code: %d\n", httpResponseCode);
        if (httpResponseCode == HTTP_CODE_OK) {
          String payload = http.getString();
          Serial.println(payload);
        }
      } else {
        Serial.printf("[HTTP] POST... failed, error: %s\n", http.errorToString(httpResponseCode).c_str());
      }
      http.end();
    } else {
      Serial.println("Wi-Fi desconectado");
    }

    cicloIrrigacao();
  }
  delay(2);
}

void atualizarBotoes() {
  for (int i = 0; i < 3; i++) {
    bool leituraFisica = (digitalRead(npk[i].pino) == LOW);

    if (leituraFisica != npk[i].leituraAnterior) {
      npk[i].tDebounce = millis();
    }

    if ((millis() - npk[i].tDebounce) >= DEBOUNCE_MS) {
      bool novoConfirmado = leituraFisica;

      if (novoConfirmado && !npk[i].confirmado) {
        npk[i].ativo = !npk[i].ativo;
        Serial.print("[BTN] ");
        Serial.print(npk[i].nome);
        Serial.println(npk[i].ativo ? ": ativado" : ": desativado");
      }

      npk[i].confirmado = novoConfirmado;
    }

    npk[i].leituraAnterior = leituraFisica;
  }
}

float adcParaPH(int adc) {
  return (4095 - adc) / 4095.0f * 14.0f;
}

void setIrrigacao(bool ligar) {
  digitalWrite(RELAY_PIN, ligar ? HIGH : LOW);
  digitalWrite(LED_PIN,   ligar ? HIGH : LOW);
}

void cicloIrrigacao() {
  float umidade     = dht.readHumidity();
  float temperatura = dht.readTemperature();

  if (isnan(umidade) || isnan(temperatura)) {
    Serial.println("[ERRO] Falha no DHT22.");
    return;
  }

  int   adcLDR = analogRead(LDR_PIN);
  float ph     = adcParaPH(adcLDR);

  int totalNPK = 0;
  for (int i = 0; i < 3; i++) {
    if (npk[i].ativo) totalNPK++;
  }

  bool soloSeco    = (umidade  <  UMIDADE_SECA);
  bool phAdequado  = (ph >= PH_MIN && ph <= PH_MAX);
  bool npkAdequado = (totalNPK >= NUTRIENTES_MIN);

  // Leituras
  Serial.println("---");
  Serial.print("Umidade: ");     Serial.print(umidade, 1);
  Serial.println(soloSeco ? "% (seco)" : "% (umido)");
  Serial.print("Temp: ");        Serial.print(temperatura, 1); Serial.println(" C");
  Serial.print("pH: ");          Serial.print(ph, 2);
  Serial.println(phAdequado ? " (adequado)" : " (inadequado)");
  Serial.print("Nutrientes: N:");Serial.print(npk[0].ativo ? "ON" : "OFF");
  Serial.print(" P:");           Serial.print(npk[1].ativo ? "ON" : "OFF");
  Serial.print(" K:");           Serial.println(npk[2].ativo ? "ON" : "OFF");

  // Decisão
  if (!soloSeco) {
    Serial.println("Solo umido. Irrigacao desligada.");
    setIrrigacao(false);
    return;
  }

  Serial.println("Solo seco, verificando...");

  if (phAdequado && npkAdequado) {
    Serial.println(">> Irrigacao ATIVADA.");
    setIrrigacao(true);
  } else {
    Serial.print(">> Irrigacao bloqueada: ");
    if (!phAdequado && !npkAdequado) Serial.println("pH e nutrientes inadequados.");
    else if (!phAdequado)            Serial.println("pH inadequado.");
    else                             Serial.println("nutrientes insuficientes.");
    setIrrigacao(false);
  }
}
