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
 * Con el argumento "demo" (campo controllerArgs del robot) no espera ordenes: avanza 1,5 m y se para.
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
#include <webots/robot.h>

#define RADIO_RUEDA 0.0625         /* m */
#define DISTANCIA_AL_CENTRO 0.2226 /* m, de cada rueda motriz al eje del robot */
#define V_MAX 1.1                  /* m/s */
#define V_MIN -0.3                 /* m/s */
#define W_MAX 0.6                  /* rad/s */
#define PASO_V 0.05
#define PASO_W 0.05

static WbDeviceTag rueda_izq, rueda_der, radio;
static double v = 0.0, w = 0.0; /* consignas de avance [m/s] y de giro [rad/s] */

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

  int tecla_anterior = -1;
  double proximo_informe = 0.0;
  while (wb_robot_step(paso) != -1) {
    /* a) teclado */
    const int tecla = wb_keyboard_get_key();
    int cambio = 0;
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
    }
    if (cambio && (tecla != tecla_anterior || tecla == ' '))
      printf("[MiR200] v = %.2f m/s   w = %.2f rad/s\n", v, w);
    tecla_anterior = tecla;

    /* b) panel de botones */
    const char *mensaje;
    while ((mensaje = wb_robot_wwi_receive_text()) != NULL) {
      if (strncmp(mensaje, "pose:", 5) == 0) {
        const int pose = atoi(mensaje + 5);
        if (radio)
          wb_emitter_send(radio, &pose, sizeof(pose)); /* se lo pasa al UR3e */
      } else if (orden(mensaje)) {
        printf("[MiR200] panel: %s -> v = %.2f m/s   w = %.2f rad/s\n", mensaje, v, w);
        cambio = 1;
      }
    }

    /* El panel muestra la velocidad: se le manda al cambiar y, por si se abre tarde, cada medio segundo. */
    if (cambio || wb_robot_get_time() >= proximo_informe) {
      informar_al_panel();
      proximo_informe = wb_robot_get_time() + 0.5;
    }
  }

  wb_robot_cleanup();
  return 0;
}
