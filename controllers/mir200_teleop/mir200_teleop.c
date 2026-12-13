/*
 * ARTEMISA - Mando del MiR200.
 *
 * Se puede manejar de dos maneras, que conviven:
 *
 *  a) Con el teclado (solo en Webots de escritorio; haz clic antes en la vista 3D):
 *       Flecha arriba / abajo      : sube / baja la velocidad de avance
 *       Flecha izquierda / derecha : gira
 *       Barra espaciadora          : parar
 *
 *  b) Con el panel de botones (ventana del robot "panel_artemisa"). Es lo que funciona en el
 *     navegador con webots.cloud, donde el teclado no llega a la simulacion. El panel manda
 *     textos como "adelante", "parar" o "pose:3" y recibe la velocidad actual.
 *
 * Limites del MiR200 real: 1,1 m/s hacia delante y 0,3 m/s hacia atras.
 * Arranca tambien los dos escaneres laser (View > Optional Rendering > Show Lidar Point Cloud para verlos).
 * Las ordenes "pose:N" del panel no son para el MiR: se reenvian por radio al UR3e.
 *
 *  c) Ruta de inspeccion automatica: tecla R, boton "Ruta automatica" del panel o argumento "ruta"
 *     (campo controllerArgs del robot). El MiR200 recorre el cuadro de baja tension, las celdas de media
 *     tension y el transformador, y va pidiendo poses al brazo. La ruta esta pensada para salir de la
 *     posicion inicial del mundo; cualquier orden manual la cancela.
 *     OJO: no es navegacion autonoma. Son tramos fijos medidos con los encoders de las ruedas, sin mapa
 *     ni deteccion de obstaculos.
 *
 * Con el argumento "demo" no espera ordenes: avanza 1,5 m y se para.
 */

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <webots/emitter.h>
#include <webots/keyboard.h>
#include <webots/lidar.h>
#include <webots/motor.h>
#include <webots/plugins/robot_window/robot_wwi.h>
#include <webots/position_sensor.h>
#include <webots/robot.h>

#define RADIO_RUEDA 0.0625         /* m */
#define DISTANCIA_AL_CENTRO 0.2226 /* m, de cada rueda motriz al eje del robot */
#define V_MAX 1.1                  /* m/s */
#define V_MIN -0.3                 /* m/s */
#define W_MAX 0.6                  /* rad/s */
#define PASO_V 0.05
#define PASO_W 0.05

static WbDeviceTag rueda_izq, rueda_der, radio, encoder_izq, encoder_der;
static double v = 0.0, w = 0.0; /* consignas de avance [m/s] y de giro [rad/s] */

/* ---- Ruta de inspeccion automatica ---- */
typedef struct {
  char tipo;    /* 'A' avanzar [m], 'G' girar [rad, + a la izquierda], 'P' pose del brazo [1-6], 'E' esperar [s] */
  double valor;
} Paso;

#define V_RUTA 0.4 /* m/s */
#define W_RUTA 0.5 /* rad/s */

static const Paso RUTA[] = {
  {'P', 1},      {'E', 1.0},
  {'A', 1.60},                  /* entra hasta quedar frente al cuadro de baja tension              */
  {'G', M_PI_2}, {'P', 4},      /* se pone paralelo al cuadro y mira a la derecha con la camara      */
  {'A', 0.20},   {'E', 3.0},    /* embarrado: aqui esta la borna recalentada                         */
  {'A', 0.76},   {'E', 3.0},    /* voltimetro, amperimetro y display                                 */
  {'P', 1},      {'A', 0.54},   /* sigue hasta las celdas de media tension                           */
  {'P', 5},      {'E', 4.0},    /* celdas: sinoptico e indicadores, con la camara alta               */
  {'P', 1},      {'E', 2.0},
  {'G', M_PI},                  /* media vuelta                                                      */
  {'A', 1.90},                  /* cruza hasta la barrera del transformador                          */
  {'P', 5},      {'E', 5.0},    /* bornas de baja tension del transformador: la otra borna caliente  */
  {'P', 1},      {'E', 2.0}};
#define N_PASOS ((int)(sizeof(RUTA) / sizeof(RUTA[0])))

static int paso_ruta = -1; /* -1 = no hay ruta en marcha */
static double ruta_izq0, ruta_der0, ruta_t0;

static void mover(void) {
  wb_motor_set_velocity(rueda_izq, (v - w * DISTANCIA_AL_CENTRO) / RADIO_RUEDA);
  wb_motor_set_velocity(rueda_der, (v + w * DISTANCIA_AL_CENTRO) / RADIO_RUEDA);
}

/* Aplica una orden de movimiento. Devuelve 1 si la orden era valida. */
static int orden(const char *o) {
  if (strcmp(o, "adelante") == 0)
    v = fmin(v + PASO_V, V_MAX);
  else if (strcmp(o, "atras") == 0)
    v = fmax(v - PASO_V, V_MIN);
  else if (strcmp(o, "izquierda") == 0)
    w = fmin(w + PASO_W, W_MAX);
  else if (strcmp(o, "derecha") == 0)
    w = fmax(w - PASO_W, -W_MAX);
  else if (strcmp(o, "parar") == 0) {
    v = 0.0;
    w = 0.0;
  } else
    return 0;
  mover();
  return 1;
}

static void pedir_pose(int pose) {
  if (radio)
    wb_emitter_send(radio, &pose, sizeof(pose)); /* se lo pasa al UR3e */
}

static void empezar_paso(int i) {
  paso_ruta = i;
  ruta_izq0 = wb_position_sensor_get_value(encoder_izq);
  ruta_der0 = wb_position_sensor_get_value(encoder_der);
  ruta_t0 = wb_robot_get_time();
}

static void cancelar_ruta(void) {
  if (paso_ruta >= 0)
    printf("[MiR200] ruta cancelada\n");
  paso_ruta = -1;
}

/* Avanza la ruta un ciclo de control. Devuelve 1 si ha cambiado la consigna de velocidad. */
static int seguir_ruta(void) {
  if (paso_ruta < 0)
    return 0;
  if (paso_ruta >= N_PASOS) {
    paso_ruta = -1;
    v = 0.0;
    w = 0.0;
    mover();
    printf("[MiR200] ruta terminada\n");
    return 1;
  }
  const Paso p = RUTA[paso_ruta];
  /* Odometria: lo que han girado las ruedas desde que empezo el paso. */
  const double izq = (wb_position_sensor_get_value(encoder_izq) - ruta_izq0) * RADIO_RUEDA;
  const double der = (wb_position_sensor_get_value(encoder_der) - ruta_der0) * RADIO_RUEDA;
  const double v_antes = v, w_antes = w;
  int hecho = 0;
  switch (p.tipo) {
    case 'A':
      v = p.valor >= 0 ? V_RUTA : -0.3;
      w = 0.0;
      hecho = fabs((izq + der) / 2.0) >= fabs(p.valor);
      break;
    case 'G':
      v = 0.0;
      w = p.valor >= 0 ? W_RUTA : -W_RUTA;
      hecho = fabs((der - izq) / (2.0 * DISTANCIA_AL_CENTRO)) >= fabs(p.valor);
      break;
    case 'P':
      pedir_pose((int)p.valor);
      hecho = 1;
      break;
    case 'E':
      v = 0.0;
      w = 0.0;
      hecho = wb_robot_get_time() - ruta_t0 >= p.valor;
      break;
  }
  if (hecho) {
    v = 0.0;
    w = 0.0;
    empezar_paso(paso_ruta + 1);
  }
  mover();
  return v != v_antes || w != w_antes;
}

static void empezar_ruta(void) {
  printf("[MiR200] ruta de inspeccion automatica (cualquier orden manual la cancela)\n");
  empezar_paso(0);
}

static void informar_al_panel(void) {
  char texto[64];
  snprintf(texto, sizeof(texto), "estado:%.2f;%.2f", v, w);
  wb_robot_wwi_send_text(texto);
}

int main(int argc, char **argv) {
  wb_robot_init();
  const int paso = (int)wb_robot_get_basic_time_step();
  const int demo = argc > 1 && strcmp(argv[1], "demo") == 0;

  rueda_izq = wb_robot_get_device("middle_left_wheel_joint");
  rueda_der = wb_robot_get_device("middle_right_wheel_joint");
  /* Control en velocidad: la posicion objetivo se pone a infinito. */
  wb_motor_set_position(rueda_izq, INFINITY);
  wb_motor_set_position(rueda_der, INFINITY);
  mover();

  radio = wb_robot_get_device("radio");
  encoder_izq = wb_robot_get_device("middle_left_wheel_joint_sensor");
  encoder_der = wb_robot_get_device("middle_right_wheel_joint_sensor");
  wb_position_sensor_enable(encoder_izq, paso);
  wb_position_sensor_enable(encoder_der, paso);

  WbDeviceTag lidar_delantero = wb_robot_get_device("lidar_delantero");
  WbDeviceTag lidar_trasero = wb_robot_get_device("lidar_trasero");
  if (lidar_delantero) {
    wb_lidar_enable(lidar_delantero, paso);
    wb_lidar_enable_point_cloud(lidar_delantero);
  }
  if (lidar_trasero) {
    wb_lidar_enable(lidar_trasero, paso);
    wb_lidar_enable_point_cloud(lidar_trasero);
  }

  if (demo) {
    printf("[MiR200] modo demo: avanza 1,5 m y se para\n");
    const double t0 = wb_robot_get_time();
    while (wb_robot_step(paso) != -1) {
      const double t = wb_robot_get_time() - t0;
      v = t > 1.0 && t < 4.0 ? 0.5 : 0.0;
      mover();
    }
    wb_robot_cleanup();
    return 0;
  }

  wb_keyboard_enable(paso);
  printf("[MiR200] Flechas del teclado (clic antes en la vista 3D) o panel de botones (doble clic sobre el robot).\n");
  printf("[MiR200] Tecla R: ruta de inspeccion automatica.\n");

  int tecla_anterior = -1;
  int ruta_pendiente = argc > 1 && strcmp(argv[1], "ruta") == 0;
  double proximo_informe = 0.0;
  while (wb_robot_step(paso) != -1) {
    if (ruta_pendiente) { /* los encoders ya tienen su primera lectura */
      ruta_pendiente = 0;
      empezar_ruta();
    }

    /* a) teclado */
    const int tecla = wb_keyboard_get_key();
    int cambio = 0;
    if (tecla == WB_KEYBOARD_UP || tecla == WB_KEYBOARD_DOWN || tecla == WB_KEYBOARD_LEFT || tecla == WB_KEYBOARD_RIGHT ||
        tecla == ' ')
      cancelar_ruta();
    switch (tecla) {
      case WB_KEYBOARD_UP:
        cambio = orden("adelante");
        break;
      case WB_KEYBOARD_DOWN:
        cambio = orden("atras");
        break;
      case WB_KEYBOARD_LEFT:
        cambio = orden("izquierda");
        break;
      case WB_KEYBOARD_RIGHT:
        cambio = orden("derecha");
        break;
      case ' ':
        cambio = orden("parar");
        break;
      case 'R':
        if (tecla != tecla_anterior && paso_ruta < 0)
          empezar_ruta();
        break;
    }
    if (cambio && (tecla != tecla_anterior || tecla == ' '))
      printf("[MiR200] v = %.2f m/s   w = %.2f rad/s\n", v, w);
    tecla_anterior = tecla;

    /* b) panel de botones */
    const char *mensaje;
    while ((mensaje = wb_robot_wwi_receive_text()) != NULL) {
      if (strcmp(mensaje, "ruta") == 0) {
        if (paso_ruta < 0)
          empezar_ruta();
      } else if (strncmp(mensaje, "pose:", 5) == 0) {
        cancelar_ruta();
        pedir_pose(atoi(mensaje + 5));
      } else if (strcmp(mensaje, "adelante") == 0 || strcmp(mensaje, "atras") == 0 || strcmp(mensaje, "izquierda") == 0 ||
                 strcmp(mensaje, "derecha") == 0 || strcmp(mensaje, "parar") == 0) {
        cancelar_ruta();
        orden(mensaje);
        printf("[MiR200] panel: %s -> v = %.2f m/s   w = %.2f rad/s\n", mensaje, v, w);
        cambio = 1;
      }
    }

    /* c) ruta automatica, si hay una en marcha */
    cambio |= seguir_ruta();

    /* El panel muestra la velocidad: se le manda al cambiar y, por si se abre tarde, cada medio segundo. */
    if (cambio || wb_robot_get_time() >= proximo_informe) {
      informar_al_panel();
      proximo_informe = wb_robot_get_time() + 0.5;
    }
  }

  wb_robot_cleanup();
  return 0;
}
