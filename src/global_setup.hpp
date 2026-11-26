/*! \file global_setup.hpp
 * \brief Parámetros de la simulación, leídos del archivo de parámetros.
 *
 * El formato del archivo y la lista de claves están documentados en
 * README.md y en params.in.
 *
 * \author Manuel Carlevaro <manuel@iflysib.unlp.edu.ar>
 */

#pragma once

#include <cstdint>
#include <string>
#include <vector>

/*! \struct Contenedor
 * \brief Geometría y material del silo, y parámetros de la excitación.
 */
struct Contenedor {
  double H = 0.0;        //!< Altura del silo
  double R = 0.0;        //!< Semiancho del silo
  double r = 0.0;        //!< Semiancho del orificio de salida (D = 2 r)
  double rest = 0.0;     //!< Coeficiente de restitución de las paredes
  double fric = 0.0;     //!< Coeficiente de fricción de las paredes
  double frec = 0.0;     //!< Frecuencia de la excitación de la base
  double gamma = 0.0;    //!< Aceleración reducida de la excitación (Gamma)
  double zero_tol = 0.0; //!< Umbral de velocidad para la adherencia (Cero_tol)
  double rho = 0.0;      //!< Fracción de amplitud del primer armónico
  double phi = 0.0;      //!< Diferencia de fase entre armónicos
};

/*! \struct PotenciaOpciones
 * \brief Opciones de las salidas de potencia (power_output.hpp). */
struct PotenciaOpciones {
  int fz_freq = 0;          //!< Frecuencia (pasos) de los .fz (0: no)
  bool mapas = false;       //!< Potencia por celdas y entre regiones
  int fase_bines = 40;      //!< Bines de fase sobre dos períodos
  double celda = 1.0;       //!< Lado de las celdas
  double x_max = 0.0;       //!< Semiancho de las celdas (0: R + 20)
  double y_min = -40.0;     //!< Límite inferior de las celdas
  double y_max = 0.0;       //!< Límite superior de las celdas (0: H)
  double cuna_h = 0.0;      //!< Altura de la cuña (0: D = 2 r)
  double costado_w = 5.0;   //!< Ancho de los costados
  double lecho_y = 15.0;    //!< Límite entre el lecho bajo y el alto
  double chorro_L = 15.0;   //!< Largo del chorro
  double fuera_y = -40.0;   //!< Debajo de esta altura, la región "fuera"
};

/*! \struct TipoGrano
 * \brief Propiedades de un tipo de grano (disco).
 */
struct TipoGrano {
  int n_granos = 0;    //!< Cantidad de granos de este tipo
  double radio = 0.0;  //!< Radio del disco
  double dens = 0.0;   //!< Densidad (masa por unidad de área)
  double fric = 0.0;   //!< Coeficiente de fricción grano-grano
  double fric_s = 0.0; //!< Coeficiente de fricción estática con la base
  double fric_d = 0.0; //!< Coeficiente de fricción dinámica con la base
  double rest = 0.0;   //!< Coeficiente de restitución
};

/*! \class GlobalSetup
 * \brief Parámetros de control del programa.
 *
 * El constructor lee y valida el archivo de parámetros y los imprime en la
 * salida estándar. Ante cualquier error termina el programa con un mensaje.
 */
class GlobalSetup {
public:
  /*! Lee, valida e imprime los parámetros de \p params_file. */
  explicit GlobalSetup(const std::string &params_file);

  /*! Imprime los parámetros en la salida estándar (líneas con '#'). */
  void print() const;

  // Contenedor, excitación y granos
  Contenedor silo;               //!< Silo y excitación
  std::vector<TipoGrano> granos; //!< Tipos de granos

  // Control de la simulación
  double dt = 0.0;             //!< Paso temporal (timeStep)
  double t_max = 0.0;          //!< Tiempo máximo de simulación (tMax)
  double t_block = 0.0;        //!< Tiempo con el orificio tapado (tBlock)
  double t_register = 0.0;     //!< Inicio de los registros (t_Register)
  int p_iter = 0;              //!< Iteraciones de posición de Box2D (pIter)
  int v_iter = 0;              //!< Iteraciones de velocidad de Box2D (vIter)
  double g = 0.0;              //!< Gravedad: carga normal sobre la base (m g)
  bool reinyeccion = false;    //!< Reinyectar los granos descargados
  int max_granos_desc = 0;     //!< Granos descargados para terminar (0: no)
  bool fondo_medicion = false; //!< Silo cerrado con fondo de medición
  bool continuous_physics = false; //!< Detección continua de colisiones (TOI)
  bool paredes_moviles = false;    //!< Paredes y tapa se mueven con la base
  double y_eliminacion = -10.0; //!< Altura bajo la cual se reinyecta o elimina
  double x_eliminacion = 0.0;   //!< |x| desde el cual se reinyecta o elimina
                                //!< (0: sin límite lateral)
  int granos_registro = 0;      //!< Comenzar el registro con esta cantidad de
                                //!< granos en el silo o menos (0: t_Register)
  int periodos_registro = 0;    //!< Terminar tras este número de períodos de
                                //!< registro (0: tMax)

  // Registros
  std::string dir_id;                 //!< Sufijo del directorio frames_<dir_id>
  std::string pre_frame_file;         //!< Prefijo de los archivos de frames
  std::string flux_file;              //!< Archivo de granos descargados
  std::string pf_file = "pf_out.dat"; //!< Archivo de packing fraction
  uint32_t rnd_seed = 0;              //!< Semilla del generador aleatorio
  int save_frame_freq = 0;            //!< Frecuencia de .xy (pasos; 0: no)
  int flux_freq = 0;                  //!< Habilita el archivo de flujo (> 0)
  int pf_freq = 0;                    //!< Frecuencia del packing fraction
  int freq_perfiles = 0;              //!< Frecuencia de perfiles en el orificio
  int n_bin_perfiles = 1;             //!< Bines de los perfiles en el orificio
  int save_ve_freq = 0;               //!< Frecuencia de .ve
  int save_contact_freq = 0;          //!< Frecuencia de fc_*.dat
  int save_base_freq = 0;             //!< Frecuencia de base_<pre>.dat
  int save_tensors_freq = 0;          //!< Frecuencia de .sxy
  int check_balance_freq = 0;         //!< Frecuencia del chequeo de balance
  bool save_energy = false;           //!< Balance de energía de la base
  bool save_power = false;            //!< Potencia exacta de los contactos
  PotenciaOpciones pot;               //!< Salidas de la potencia
  bool comprimir_salidas = false;     //!< Salidas por frame en gzip (.gz)

  // Región de interés (ROI) para las salidas por grano y por contacto
  bool save_roi_only = false; //!< false: todo el sistema
  double x_roi = 0.0;         //!< Semiancho del ROI: |x| <= x_roi
  double y_min_roi = 0.0;     //!< Límite inferior del ROI en y
  double y_max_roi = 0.0;     //!< Límite superior del ROI en y

  // Procedencia
  std::string params_file; //!< Nombre del archivo de parámetros
  std::string params_hash; //!< Hash FNV-1a (hex) del archivo de parámetros

private:
  void load(const std::string &params_file);
};
