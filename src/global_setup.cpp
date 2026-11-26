/*! \file global_setup.cpp
 * \brief Lectura, validación e impresión de los parámetros de la simulación.
 *
 * Formato del archivo: una línea "clave: valor" por parámetro. Los
 * comentarios empiezan con '#' o '//' y pueden ir al final de una línea. La
 * clave "noTipoGranos: N" debe estar seguida de N líneas con los datos de
 * cada tipo de grano.
 *
 * La lectura es estricta: una clave desconocida, repetida o mal formada, la
 * ausencia de un parámetro obligatorio o un valor fuera de rango terminan el
 * programa con un mensaje de error.
 *
 * \author Manuel Carlevaro <manuel@iflysib.unlp.edu.ar>
 */

#include "global_setup.hpp"

#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>

using std::cout;
using std::endl;
using std::string;

GlobalSetup::GlobalSetup(const string &params_file_name)
    : params_file(params_file_name) {
  load(params_file);
  print();
}

namespace {

[[noreturn]] void param_error(const string &msg) {
  cout << "ERROR (parámetros): " << msg << endl;
  std::exit(1);
}

/*! Quita los comentarios ('#' o '//') y los espacios en los extremos. */
string strip_comment(const string &line) {
  size_t cut = line.size();
  size_t p = line.find('#');
  if (p != string::npos) cut = p;
  p = line.find("//");
  if (p != string::npos && p < cut) cut = p;
  string s = line.substr(0, cut);
  size_t i = s.find_first_not_of(" \t\r");
  if (i == string::npos) return "";
  size_t j = s.find_last_not_of(" \t\r");
  return s.substr(i, j - i + 1);
}

double to_double(const string &key, const string &val) {
  size_t pos = 0;
  double d = 0.0;
  try {
    d = std::stod(val, &pos);
  } catch (const std::exception &) {
    param_error("valor no numérico para " + key + " '" + val + "'");
  }
  if (pos != val.size())
    param_error("valor no numérico para " + key + " '" + val + "'");
  return d;
}

long to_long(const string &key, const string &val) {
  size_t pos = 0;
  long l = 0;
  try {
    l = std::stol(val, &pos);
  } catch (const std::exception &) {
    param_error("valor entero inválido para " + key + " '" + val + "'");
  }
  if (pos != val.size())
    param_error("valor entero inválido para " + key + " '" + val + "'");
  return l;
}

bool to_bool(const string &key, const string &val) {
  if (val == "T" || val == "t") return true;
  if (val == "F" || val == "f") return false;
  param_error("valor lógico inválido para " + key + " '" + val +
              "' (use T o F)");
}

/*! Hash FNV-1a de 64 bits, en hexadecimal (identifica el archivo). */
string fnv1a_hex(const string &data) {
  uint64_t h = 1469598103934665603ULL;
  for (unsigned char c : data) {
    h ^= c;
    h *= 1099511628211ULL;
  }
  std::ostringstream oss;
  oss << std::hex << std::setw(16) << std::setfill('0') << h;
  return oss.str();
}

} // namespace

void GlobalSetup::load(const string &input_file) {
  std::ifstream fin(input_file);
  if (!fin.is_open()) {
    cout << "ERROR: No se puede abrir el archivo " << input_file << endl;
    std::exit(1);
  }
  std::stringstream buffer;
  buffer << fin.rdbuf();
  const string content = buffer.str();
  params_hash = fnv1a_hex(content);

  // Claves admitidas: true = obligatoria, false = opcional
  const std::map<string, bool> known = {
      {"rand_seed:", true},
      {"altura_silo:", true},
      {"radio_silo:", true},
      {"radio_out_silo:", true},
      {"restitucion_silo:", true},
      {"friccion_silo:", true},
      {"Amplitud_exitacion_gamma:", true},
      {"Frecuencia_exitacion:", true},
      {"Cero_tol:", true},
      {"rho:", true},
      {"fase_phi:", false},
      {"noTipoGranos:", true},
      {"timeStep:", true},
      {"tMax:", true},
      {"tBlock:", true},
      {"t_Register:", true},
      {"maxGranosDesc:", false},
      {"pIter:", true},
      {"vIter:", true},
      {"g:", true},
      {"do_reinyection:", true},
      {"fondo_medicion:", false},
      {"continuous_physics:", false},
      {"paredes_moviles:", false},
      {"y_eliminacion:", false},
      {"x_eliminacion:", false},
      {"granos_registro:", false},
      {"periodos_registro:", false},
      {"dirID:", true},
      {"preFrameFile:", true},
      {"saveFrameFreq:", true},
      {"fluxFile:", true},
      {"fluxFreq:", true},
      {"packing_fraction_out_freq:", false},
      {"pf_file:", false},
      {"freq_perfiles:", false},
      {"n_bin_perfiles:", false},
      {"save_ve_freq:", false},
      {"freq_save_contacts:", false},
      {"save_base_freq:", false},
      {"save_tensors_freq:", false},
      {"check_balance_freq:", false},
      {"save_energy:", false},
      {"save_power:", false},
      {"save_fz_freq:", false},
      {"save_power_maps:", false},
      {"fase_bines:", false},
      {"celdas_ancho:", false},
      {"celdas_x_max:", false},
      {"celdas_y_min:", false},
      {"celdas_y_max:", false},
      {"reg_cuna_h:", false},
      {"reg_costado_w:", false},
      {"reg_lecho_y:", false},
      {"reg_chorro_L:", false},
      {"reg_fuera_y:", false},
      {"comprimir_salidas:", false},
      {"save_roi_only:", false},
      {"x_roi:", false},
      {"y_min_roi:", false},
      {"y_max_roi:", false},
  };

  std::map<string, string> vals;
  std::vector<string> grain_lines;
  int pending_grains = 0;
  std::istringstream lines(content);
  string raw;
  int n_line = 0;
  while (std::getline(lines, raw)) {
    ++n_line;
    string line = strip_comment(raw);
    if (line.empty()) continue;
    if (pending_grains > 0) {
      grain_lines.push_back(line);
      --pending_grains;
      continue;
    }
    std::istringstream iss(line);
    string key, val, extra;
    iss >> key >> val;
    if (key.empty() || key.back() != ':' || val.empty() || (iss >> extra))
      param_error("línea " + std::to_string(n_line) + " mal formada: '" + line +
                  "'");
    if (key == "atenuacion_rotacional:")
      param_error("atenuacion_rotacional ya no se usa (línea " +
                  std::to_string(n_line) +
                  "): la rotación se amortigua por fricción de pivoteo con la "
                  "base, con fric_b_s y fric_b_d. Elimine la línea.");
    if (!known.count(key))
      param_error("clave desconocida '" + key + "' en la línea " +
                  std::to_string(n_line));
    if (vals.count(key))
      param_error("clave repetida '" + key + "' en la línea " +
                  std::to_string(n_line));
    vals[key] = val;
    if (key == "noTipoGranos:") {
      long n = to_long(key, val);
      if (n <= 0) param_error("noTipoGranos debe ser > 0.");
      pending_grains = static_cast<int>(n);
    }
  }
  if (pending_grains > 0)
    param_error("faltan " + std::to_string(pending_grains) +
                " líneas de tipos de granos.");
  for (const auto &[key, required] : known) {
    if (required && !vals.count(key))
      param_error("falta el parámetro obligatorio '" + key + "'");
  }

  auto has = [&](const string &k) { return vals.count(k) > 0; };
  auto D = [&](const string &k) { return to_double(k, vals.at(k)); };
  auto L = [&](const string &k) { return to_long(k, vals.at(k)); };
  auto B = [&](const string &k) { return to_bool(k, vals.at(k)); };
  auto check = [](bool ok, const string &msg) {
    if (!ok) param_error(msg);
  };

  long seed = L("rand_seed:");
  check(seed > 0, "rand_seed debe ser > 0.");
  rnd_seed = static_cast<uint32_t>(seed);

  // Contenedor y excitación
  silo.H = D("altura_silo:");
  silo.R = D("radio_silo:");
  silo.r = D("radio_out_silo:");
  silo.rest = D("restitucion_silo:");
  silo.fric = D("friccion_silo:");
  silo.gamma = D("Amplitud_exitacion_gamma:");
  silo.frec = D("Frecuencia_exitacion:");
  silo.zero_tol = D("Cero_tol:");
  silo.rho = D("rho:");
  silo.phi = has("fase_phi:") ? D("fase_phi:") : 0.0;
  check(silo.H > 0, "altura_silo debe ser > 0.");
  check(silo.R > 0, "radio_silo debe ser > 0.");
  check(silo.r > 0 && silo.r < silo.R,
        "radio_out_silo debe cumplir 0 < radio_out_silo < radio_silo.");
  check(silo.rest >= 0 && silo.rest <= 1,
        "restitucion_silo debe estar en [0, 1].");
  check(silo.fric >= 0, "friccion_silo debe ser >= 0.");
  check(silo.gamma > 0, "Amplitud_exitacion_gamma debe ser > 0.");
  check(silo.frec > 0, "Frecuencia_exitacion debe ser > 0.");
  check(silo.zero_tol > 0, "Cero_tol debe ser > 0.");
  check(silo.rho > 0 && silo.rho < 1, "rho debe cumplir 0 < rho < 1.");

  // Granos: noGranos radio nLados dens fric fric_b_s fric_b_d rest
  const int n_tipos = static_cast<int>(L("noTipoGranos:"));
  granos.resize(n_tipos);
  for (int i = 0; i < n_tipos; i++) {
    std::istringstream iss(grain_lines[i]);
    TipoGrano &gr = granos[i];
    int n_lados = 0;
    string extra;
    if (!(iss >> gr.n_granos >> gr.radio >> n_lados >> gr.dens >> gr.fric >>
          gr.fric_s >> gr.fric_d >> gr.rest) ||
        (iss >> extra))
      param_error("línea de tipo de grano " + std::to_string(i + 1) +
                  " mal formada: '" + grain_lines[i] +
                  "' (se esperan 8 valores: noGranos radio nLados dens fric "
                  "fric_b_s fric_b_d rest)");
    const string id = "grano tipo " + std::to_string(i + 1) + ": ";
    check(gr.n_granos >= 0, id + "el número de granos debe ser >= 0.");
    check(gr.radio >= 0.01, id + "el radio debe ser >= 0.01.");
    check(n_lados == 1, id + "por ahora solo se admiten discos (nLados = 1).");
    check(gr.dens > 0, id + "la densidad debe ser > 0.");
    check(gr.fric >= 0, id + "el coeficiente de rozamiento debe ser >= 0.");
    check(gr.fric_s >= 0 && gr.fric_d >= 0,
          id + "los coeficientes de fricción con la base deben ser >= 0.");
    check(gr.fric_s >= gr.fric_d, id + "debe cumplirse fric_b_s >= fric_b_d.");
    check(gr.rest >= 0 && gr.rest <= 1,
          id + "la restitución debe estar en [0, 1].");
  }

  // Control de la simulación
  dt = D("timeStep:");
  t_max = D("tMax:");
  t_block = D("tBlock:");
  t_register = D("t_Register:");
  p_iter = static_cast<int>(L("pIter:"));
  v_iter = static_cast<int>(L("vIter:"));
  g = D("g:");
  reinyeccion = B("do_reinyection:");
  max_granos_desc =
      has("maxGranosDesc:") ? static_cast<int>(L("maxGranosDesc:")) : 0;
  fondo_medicion = has("fondo_medicion:") ? B("fondo_medicion:") : false;
  continuous_physics =
      has("continuous_physics:") ? B("continuous_physics:") : false;
  paredes_moviles = has("paredes_moviles:") ? B("paredes_moviles:") : false;
  if (has("y_eliminacion:")) y_eliminacion = D("y_eliminacion:");
  if (has("x_eliminacion:")) x_eliminacion = D("x_eliminacion:");
  granos_registro =
      has("granos_registro:") ? static_cast<int>(L("granos_registro:")) : 0;
  periodos_registro =
      has("periodos_registro:") ? static_cast<int>(L("periodos_registro:")) : 0;
  check(dt > 0, "timeStep debe ser > 0.");
  check(t_max > 0, "tMax debe ser > 0.");
  check(t_block >= 0 && t_block <= t_max, "tBlock debe estar en [0, tMax].");
  check(t_register >= 0 && t_register <= t_max,
        "t_Register debe estar en [0, tMax].");
  check(p_iter > 0 && v_iter > 0, "pIter y vIter deben ser > 0.");
  check(g >= 0, "g debe ser >= 0.");
  check(max_granos_desc >= 0, "maxGranosDesc debe ser >= 0.");
  check(y_eliminacion < 0, "y_eliminacion debe ser < 0.");
  check(x_eliminacion >= 0, "x_eliminacion debe ser >= 0 (0: sin límite).");
  check(granos_registro >= 0, "granos_registro debe ser >= 0.");
  check(periodos_registro >= 0, "periodos_registro debe ser >= 0.");

  // Salidas
  dir_id = vals.at("dirID:");
  pre_frame_file = vals.at("preFrameFile:");
  flux_file = vals.at("fluxFile:");
  save_frame_freq = static_cast<int>(L("saveFrameFreq:"));
  flux_freq = static_cast<int>(L("fluxFreq:"));
  auto opt_freq = [&](const string &k) {
    int f = has(k) ? static_cast<int>(L(k)) : 0;
    check(f >= 0, k + " debe ser >= 0.");
    return f;
  };
  pf_freq = opt_freq("packing_fraction_out_freq:");
  freq_perfiles = opt_freq("freq_perfiles:");
  save_ve_freq = opt_freq("save_ve_freq:");
  save_contact_freq = opt_freq("freq_save_contacts:");
  save_base_freq = opt_freq("save_base_freq:");
  save_tensors_freq = opt_freq("save_tensors_freq:");
  check_balance_freq = opt_freq("check_balance_freq:");
  save_energy = has("save_energy:") ? B("save_energy:") : false;
  save_power = has("save_power:") ? B("save_power:") : false;
  pot.fz_freq = opt_freq("save_fz_freq:");
  pot.mapas = has("save_power_maps:") ? B("save_power_maps:") : false;
  if (has("fase_bines:")) pot.fase_bines = static_cast<int>(L("fase_bines:"));
  if (has("celdas_ancho:")) pot.celda = D("celdas_ancho:");
  pot.x_max = has("celdas_x_max:") ? D("celdas_x_max:") : silo.R + 20.0;
  if (has("celdas_y_min:")) pot.y_min = D("celdas_y_min:");
  pot.y_max = has("celdas_y_max:") ? D("celdas_y_max:") : silo.H;
  pot.cuna_h = has("reg_cuna_h:") ? D("reg_cuna_h:") : 2.0 * silo.r;
  if (has("reg_costado_w:")) pot.costado_w = D("reg_costado_w:");
  if (has("reg_lecho_y:")) pot.lecho_y = D("reg_lecho_y:");
  if (has("reg_chorro_L:")) pot.chorro_L = D("reg_chorro_L:");
  if (has("reg_fuera_y:")) pot.fuera_y = D("reg_fuera_y:");
  check((pot.fz_freq == 0 && !pot.mapas) || save_power,
        "save_fz_freq y save_power_maps requieren save_power: T.");
  check(pot.fase_bines > 0 && pot.celda > 0 && pot.x_max > 0 &&
            pot.y_min < pot.y_max,
        "opciones de las celdas de potencia inválidas.");
  comprimir_salidas =
      has("comprimir_salidas:") ? B("comprimir_salidas:") : false;
  check(!save_power || save_energy, "save_power requiere save_energy: T.");
  check(save_frame_freq >= 0, "saveFrameFreq debe ser >= 0.");
  check(flux_freq >= 0, "fluxFreq debe ser >= 0.");
  if (has("pf_file:")) pf_file = vals.at("pf_file:");
  if (has("n_bin_perfiles:"))
    n_bin_perfiles = static_cast<int>(L("n_bin_perfiles:"));
  check(n_bin_perfiles > 0, "n_bin_perfiles debe ser > 0.");

  // ROI
  save_roi_only = has("save_roi_only:") ? B("save_roi_only:") : false;
  if (save_roi_only) {
    check(has("x_roi:") && has("y_min_roi:") && has("y_max_roi:"),
          "con save_roi_only: T se requieren x_roi, y_min_roi e y_max_roi.");
    x_roi = D("x_roi:");
    y_min_roi = D("y_min_roi:");
    y_max_roi = D("y_max_roi:");
    check(x_roi >= silo.r,
          "x_roi debe ser >= radio_out_silo: el ROI guardado tiene que "
          "contener la franja del orificio (|x| <= r), que es la que se "
          "analiza.");
    check(y_max_roi > y_min_roi, "y_max_roi debe ser > y_min_roi.");
  }
}

void GlobalSetup::print() const {
  cout << "# Archivo de parámetros: " << params_file << endl;
  cout << "#\tHash FNV-1a del archivo de parámetros: " << params_hash << endl;
  cout << "#\tValor de la semilla del generador de números aleatorios: "
       << rnd_seed << endl;
  cout << "# Parámetros de la simulación con Box2D: " << endl;
  cout << "# Contenedor: " << endl;
  cout << "#\tAltura del silo: " << silo.H << endl;
  cout << "#\tRadio del silo: " << silo.R << endl;
  cout << "#\tRadio del orificio de salida del silo: " << silo.r << endl;
  cout << "#\tCoeficiente de restitución del contenedor: " << silo.rest << endl;
  cout << "#\tCoeficiente de fricción del contenedor: " << silo.fric << endl;
  cout << "#\tFrecuencia de la excitación armónica: " << silo.frec << " Hz."
       << endl;
  cout << "#\tAmplitud de la excitación armónica (reducida - Gamma): "
       << silo.gamma << endl;
  cout << "#\tTolerancia para comparación con cero de velocidad: "
       << silo.zero_tol << endl;
  cout << "#\tProporción de amplitudes entre armónicos (rho): " << silo.rho
       << endl;
  cout << "#\tDiferencia de fase phi entre armónicos: " << silo.phi << endl;
  cout << "# Granos: " << endl;
  cout << "# \tNúmero de tipos de granos: " << granos.size() << endl;
  for (size_t i = 0; i < granos.size(); i++) {
    const TipoGrano &gr = granos[i];
    cout << "# \tGrano tipo " << i + 1 << ":" << endl;
    cout << "# \t   Número de granos: " << gr.n_granos << endl;
    cout << "# \t   Radio = " << gr.radio << endl;
    cout << "# \t   Densidad (masa por unidad de área) = " << gr.dens << endl;
    cout << "# \t   Coeficiente de fricción grano-grano = " << gr.fric << endl;
    cout << "# \t   Coeficiente de fricción estática c/base = " << gr.fric_s
         << endl;
    cout << "# \t   Coeficiente de fricción dinámica c/base = " << gr.fric_d
         << endl;
    cout << "# \t   Coeficiente de restitución = " << gr.rest << endl;
    cout << "# \t   Geometría: ";
    cout << "Disco." << endl;
  }
  cout << "# Parámetros de control de la simulación:" << endl;
  cout << "# \t Paso de integración: " << dt << endl;
  cout << "# \t Tiempo de simulación con salida bloqueada: " << t_block << endl;
  cout << "# \t Tiempo máximo de simulación: " << t_max << endl;
  cout << "# \t Máx. granos descargados para parar: ";
  if (max_granos_desc > 0)
    cout << max_granos_desc << endl;
  else
    cout << "(deshabilitado)" << endl;
  cout << "# \t Iteraciones para restricciones de posición: " << p_iter << endl;
  cout << "# \t Iteraciones para restricciones de velocidad: " << v_iter
       << endl;
  cout << "# \t Gravedad g (carga normal sobre la base): " << g << endl;
  cout << "# \t ¿Se reinyectan los granos descargados? "
       << (reinyeccion ? "Sí." : "No.") << endl;
  cout << "# \t ¿Detección continua de colisiones (TOI, bullets)? "
       << (continuous_physics ? "Sí." : "No.") << endl;
  cout << "# \t ¿Silo cerrado con fondo de medición (gID=-200)? "
       << (fondo_medicion ? "Sí." : "No.") << endl;

  cout << "# Parámetros de estadísticas y registros:" << endl;
  cout << "# \t Identificador de carpeta y archivos: " << dir_id << endl;
  cout << "# \t Tiempo de inicio de registros: " << t_register << endl;
  cout << "# \t Prefijo de archivos de frames: " << pre_frame_file << endl;
  cout << "# \t Frecuencia de guardado de frames: " << save_frame_freq << endl;
  cout << "# \t Frecuencia de guardado del packing fraction en la salida: "
       << pf_freq << endl;
  cout << "# \t Archivo de guardado del packing fraction: " << pf_file << endl;
  cout << "# \t Frecuencia de actualización de perfiles pf-v: " << freq_perfiles
       << endl;
  cout << "# \t Número de bins en perfiles pf-v: " << n_bin_perfiles << endl;
  cout << "# \t Frecuencia de guardado de velocidades y energías: "
       << save_ve_freq << endl;
  cout << "# \t Frecuencia de guardado de tensores de estrés: "
       << save_tensors_freq << endl;
  cout << "# \t Frecuencia de guardado de fuerzas de contacto: "
       << save_contact_freq << endl;
  if (save_base_freq > 0)
    cout << "# \t Frecuencia de guardado de la tabla de la base: "
         << save_base_freq << endl;
  cout << "# \t Frecuencia del chequeo de balance de fuerzas: "
       << check_balance_freq << endl;
  cout << "# \t Balance de energía: " << (save_energy ? "Sí" : "No") << endl;
  if (save_power)
    cout << "# \t Potencia exacta de los contactos: Sí (.fz cada "
         << pot.fz_freq << " pasos, mapas: " << (pot.mapas ? "Sí" : "No")
         << ")" << endl;
  if (paredes_moviles)
    cout << "# \t Paredes y tapa se mueven con la base." << endl;
  if (y_eliminacion != -10.0 || x_eliminacion > 0)
    cout << "# \t Eliminación (o reinyección) de granos descargados: y < "
         << y_eliminacion
         << (x_eliminacion > 0 ? ", |x| > " + std::to_string(x_eliminacion)
                               : string(""))
         << endl;
  if (granos_registro > 0)
    cout << "# \t El registro comienza (al inicio de un período, desde "
            "t_Register) con "
         << granos_registro << " granos en el silo o menos." << endl;
  if (periodos_registro > 0)
    cout << "# \t El registro dura " << periodos_registro << " períodos."
         << endl;
  if (comprimir_salidas)
    cout << "# \t Salidas por frame comprimidas (gzip, 9 cifras)." << endl;
  cout << "# \t Guardar solo partículas en ROI: "
       << (save_roi_only ? "Sí" : "No") << endl;
  if (save_roi_only) {
    cout << "# \t ROI: x = [-" << x_roi << ", " << x_roi << "], y = ["
         << y_min_roi << ", " << y_max_roi << "]" << endl;
  }

  cout << "# Fin lectura de parámetros." << endl;
}
