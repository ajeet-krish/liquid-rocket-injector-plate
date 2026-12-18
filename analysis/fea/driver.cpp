// 3D T10 thermo-mechanical-free static FEA driver for the rocket injector
// assembly using the CrucibleFEA library (headers + libcrucible_fea.a).
//
// Loads the Python-prepared mesh bundle, applies pressure groups, fixed bolt
// hole constraints and unilateral z-normal penalty contact at the flange faces,
// solves with CG, and writes displacement/stress binary fields plus summary.

#include "fea.hpp"
#include "loads_3d.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace fs = std::filesystem;

struct FaceRec {
    std::array<int, 6> nodes;
    int group;
    int body;
};

struct ContactPair {
    int slave;
    int master;
    int iface;  // 0 upper dome-faceplate, 1 lower faceplate-adapter
};

static std::vector<double> read_numbers(const std::string& path, size_t expected = 0) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("cannot open " + path);
    std::vector<double> vals;
    double x;
    while (in >> x) vals.push_back(x);
    if (expected && vals.size() != expected) {
        throw std::runtime_error("unexpected count in " + path);
    }
    return vals;
}

static std::vector<std::array<int, 10>> read_tets(const std::string& path,
                                                  std::vector<int>& body_ids) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("cannot open " + path);
    std::vector<std::array<int, 10>> out;
    std::string line;
    while (std::getline(in, line)) {
        if (line.empty()) continue;
        std::istringstream ss(line);
        std::array<int, 10> t{};
        int b = 0;
        for (int i = 0; i < 10; ++i) ss >> t[i];
        ss >> b;
        out.push_back(t);
        body_ids.push_back(b);
    }
    return out;
}

int main(int argc, char** argv) {
    if (argc < 5) {
        std::cerr << "usage: injector_fea <mesh_dir> <operating|proof> <baffle_dp_pa> <out_dir> [max_contact_iter]\n";
        return 1;
    }
    const std::string mesh_dir = argv[1];
    const std::string load_case = argv[2];
    const double baffle_dp_pa = std::stod(argv[3]);
    const std::string out_dir = argv[4];
    const int max_contact_iter = (argc >= 6) ? std::stoi(argv[5]) : 8;

    // ---- read mesh bundle ----
    auto node_vals = read_numbers(mesh_dir + "/nodes.txt");
    const int nnodes = static_cast<int>(node_vals.size() / 3);
    std::vector<int> body_ids;
    auto tet_conn = read_tets(mesh_dir + "/tets.txt", body_ids);
    const int ntets = static_cast<int>(tet_conn.size());

    std::vector<FaceRec> faces;
    {
        std::ifstream in(mesh_dir + "/faces.txt");
        if (!in) throw std::runtime_error("cannot open faces.txt");
        FaceRec fr;
        while (in >> fr.nodes[0] >> fr.nodes[1] >> fr.nodes[2] >> fr.nodes[3] >> fr.nodes[4] >> fr.nodes[5] >> fr.group >> fr.body) {
            faces.push_back(fr);
        }
    }
    std::vector<ContactPair> pairs;
    {
        std::ifstream in(mesh_dir + "/contact_pairs.txt");
        if (!in) throw std::runtime_error("cannot open contact_pairs.txt");
        ContactPair cp;
        while (in >> cp.slave >> cp.master >> cp.iface) pairs.push_back(cp);
    }
    std::vector<int> fixed_nodes;
    {
        std::ifstream in(mesh_dir + "/fixed_nodes.txt");
        if (!in) throw std::runtime_error("cannot open fixed_nodes.txt");
        int n;
        while (in >> n) fixed_nodes.push_back(n);
    }
    auto params = read_numbers(mesh_dir + "/params.txt", 3);
    const double T = params[0];
    const double z_b0 = params[1];
    const double z_b1 = params[2];

    set_dimension(3);
    g_dim = 3;
    Mesh m;
    m.dim = 3;
    m.mat = Material{193.0e9, 0.30, 8000.0, 0.0, 16.0e-6, 15.0, 500.0};
    m.nodes.resize(nnodes);
    for (int i = 0; i < nnodes; ++i) {
        m.nodes[i] = {node_vals[3 * i], node_vals[3 * i + 1], node_vals[3 * i + 2]};
    }
    m.tet10_elements = tet_conn;

    // ---- material and geometry summary ----
    double minx = 1e9, maxx = -1e9, miny = 1e9, maxy = -1e9, minz = 1e9, maxz = -1e9;
    for (const auto& p : m.nodes) {
        minx = std::min(minx, p.x); maxx = std::max(maxx, p.x);
        miny = std::min(miny, p.y); maxy = std::max(maxy, p.y);
        minz = std::min(minz, p.z); maxz = std::max(maxz, p.z);
    }
    std::cout << "Loaded assembly mesh: " << nnodes << " nodes, " << ntets
              << " T10 elements, " << m.num_dofs() << " DOFs\n";
    std::cout << "bbox m: [" << minx << "," << maxx << "] x [" << miny << "," << maxy
              << "] x [" << minz << "," << maxz << "]\n";
    std::cout << "load case " << load_case << " baffle_dp_pa=" << baffle_dp_pa
              << " T=" << T << " baffle_z=[" << z_b0 << "," << z_b1 << "]\n";

    // ---- fixed bolt hole constraints ----
    m.dirichlet.reserve(fixed_nodes.size() * 3);
    for (int n : fixed_nodes) {
        for (int d = 0; d < 3; ++d) m.dirichlet.push_back({n, d, 0.0});
    }

    // ---- pressure loads ----
    double p_upper = 6.0e6, p_plenum = 6.0e6, p_down = 0.0;
    if (load_case == "operating") {
        p_upper = 4.5e6 + baffle_dp_pa;
        p_plenum = 4.5e6;
        p_down = 3.5e6;
    } else if (load_case != "proof") {
        throw std::runtime_error("load_case must be operating or proof");
    }
    std::vector<std::vector<std::vector<int>>> group_faces(6);
    for (const auto& f : faces) {
        std::vector<int> v(f.nodes.begin(), f.nodes.end());
        group_faces[f.group].push_back(v);
    }
    std::cout << "Applying pressure groups: p_upper=" << p_upper / 1e6
              << " MPa p_plenum=" << p_plenum / 1e6 << " MPa p_down=" << p_down / 1e6 << " MPa\n";
    loads_3d::apply_surface_pressure(m, group_faces[1], p_upper, true);
    loads_3d::apply_surface_pressure(m, group_faces[2], p_plenum, true);
    if (p_down != 0.0) loads_3d::apply_surface_pressure(m, group_faces[3], p_down, true);
    loads_3d::apply_surface_pressure(m, group_faces[4],
        [&](const Node& p, const std::array<double, 3>&) {
            double z = std::max(0.0, std::min(T, p.z));
            return p_down + (p_plenum - p_down) * (z / T);
        }, true);
    if (p_upper != p_plenum) {
        loads_3d::apply_surface_pressure(m, group_faces[5],
            [&](const Node& p, const std::array<double, 3>&) {
                double frac = (z_b1 > z_b0) ? (p.z - z_b0) / (z_b1 - z_b0) : 0.0;
                frac = std::max(0.0, std::min(1.0, frac));
                return p_plenum + (p_upper - p_plenum) * frac;
            }, true);
    }

    // ---- contact active set ----
    const double k_contact = 2.0e10;  // N/m per node pair (z-normal)
    std::vector<char> active(pairs.size(), 0);
    for (size_t i = 0; i < pairs.size(); ++i) {
        if (pairs[i].iface == 1) active[i] = 1;  // lower interface starts closed
    }
    std::vector<double> u;
    fea::SolverConfig cfg;
    cfg.solver = LinearSolverType::CG;
    cfg.prec = preconditioners::PreconditionerType::BLOCK_JACOBI;
    cfg.bc_mode = BCEnforcement::ELIMINATION;
    cfg.integration = IntegrationType::FULL;
    cfg.cg_max_iter = 20000;
    cfg.cg_tol = 1e-8;
    cfg.verbose = true;

    fea::SolveResult res;
    int iter_used = 0;
    for (int it = 0; it < max_contact_iter; ++it) {
        iter_used = it + 1;
        m.springs.clear();
        for (size_t i = 0; i < pairs.size(); ++i) {
            if (!active[i]) continue;
            m.springs.push_back(TieSpring{pairs[i].slave, pairs[i].master, 2, k_contact});
        }
        std::cout << "--- contact iteration " << iter_used
                  << " active pairs " << m.springs.size() << "/" << pairs.size() << " ---\n";
        res = fea::solve(m, cfg);
        u = res.displacement;
        // compute openings and update active set
        int changed = 0, nactive = 0;
        std::vector<char> next = active;
        double max_open = -1e30, max_pen = -1e30;
        for (size_t i = 0; i < pairs.size(); ++i) {
            const auto& cp = pairs[i];
            double uz_s = u[m.dof_index(cp.slave, 2)];
            double uz_m = u[m.dof_index(cp.master, 2)];
            double opening;
            if (cp.iface == 0) opening = uz_m - uz_s;  // upper: dome above faceplate
            else opening = uz_s - uz_m;                // lower: faceplate above adapter
            double pen = -opening;
            max_open = std::max(max_open, opening);
            max_pen = std::max(max_pen, pen);
            if (active[i] && opening > 1e-8) {
                next[i] = 0; changed++;
            } else if (!active[i] && pen > 1e-8) {
                next[i] = 1; changed++;
            }
            nactive += next[i] ? 1 : 0;
        }
        std::cout << "  contact update: active=" << nactive << " changed=" << changed
                  << " max_open(mm)=" << max_open * 1e3 << " max_pen(mm)=" << max_pen * 1e3 << "\n";
        if (changed == 0) break;
        active = next;
    }

    // final recompute of openings with final active set already corresponds to res
    double max_open = -1e30, max_pen = -1e30;
    int active_count = 0;
    for (size_t i = 0; i < pairs.size(); ++i) {
        if (active[i]) active_count++;
        const auto& cp = pairs[i];
        double uz_s = u[m.dof_index(cp.slave, 2)];
        double uz_m = u[m.dof_index(cp.master, 2)];
        double opening = (cp.iface == 0) ? (uz_m - uz_s) : (uz_s - uz_m);
        max_open = std::max(max_open, opening);
        max_pen = std::max(max_pen, -opening);
    }

    // Global z reaction equilibrium: compare sum of bolt-hole z reactions to applied z load.
    double fz_applied = 0.0;
    for (const auto& bc : m.neumann) {
        if (bc.dof == 2) fz_applied += bc.value;
    }
    auto f_app_vec = fea::build_rhs(m);
    auto K_coo0 = fea::assemble(m);
    auto K0 = K_coo0.to_csr();
    double fz_reaction = 0.0;
    for (int fn : fixed_nodes) {
        int dof = m.dof_index(fn, 2);
        double ku = 0.0;
        for (int k = K0.row_ptr[dof]; k < K0.row_ptr[dof + 1]; ++k) {
            ku += K0.values[k] * u[K0.col_ind[k]];
        }
        fz_reaction += (ku - f_app_vec[dof]);
    }
    double eq_err_pct = std::abs(fz_reaction + fz_applied) / std::max(std::abs(fz_applied), 1.0) * 100.0;

    // ---- write outputs ----
    fs::create_directories(out_dir);
    {
        std::ofstream f(out_dir + "/u.bin", std::ios::binary);
        for (int i = 0; i < nnodes; ++i) {
            for (int d = 0; d < 3; ++d) {
                double v = u[m.dof_index(i, d)];
                f.write(reinterpret_cast<const char*>(&v), sizeof(double));
            }
        }
    }
    {
        std::ofstream f(out_dir + "/stress.bin", std::ios::binary);
        for (int e = 0; e < ntets; ++e) {
            const auto& s = res.stresses[e];
            double vals[7] = {s.von_mises, s.sigma_xx, s.sigma_yy, s.sigma_zz,
                              s.sigma_xy, s.sigma_yz, s.sigma_xz};
            f.write(reinterpret_cast<const char*>(vals), sizeof(vals));
        }
    }
    double max_disp = 0.0;
    for (int i = 0; i < nnodes; ++i) {
        double ux = u[m.dof_index(i, 0)];
        double uy = u[m.dof_index(i, 1)];
        double uz = u[m.dof_index(i, 2)];
        max_disp = std::max(max_disp, std::sqrt(ux * ux + uy * uy + uz * uz));
    }
    double max_vm = 0.0;
    for (int e = 0; e < ntets; ++e) max_vm = std::max(max_vm, res.stresses[e].von_mises);

    {
        std::ofstream j(out_dir + "/solver_summary.json");
        j << std::setprecision(10);
        j << "{\n";
        j << "  \"variant_dir\": \"" << mesh_dir << "\",\n";
        j << "  \"load_case\": \"" << load_case << "\",\n";
        j << "  \"baffle_dp_pa\": " << baffle_dp_pa << ",\n";
        j << "  \"p_upper_pa\": " << p_upper << ",\n";
        j << "  \"p_plenum_pa\": " << p_plenum << ",\n";
        j << "  \"p_down_pa\": " << p_down << ",\n";
        j << "  \"nodes\": " << nnodes << ",\n";
        j << "  \"tets\": " << ntets << ",\n";
        j << "  \"dofs\": " << m.num_dofs() << ",\n";
        j << "  \"contact_iterations\": " << iter_used << ",\n";
        j << "  \"contact_pairs_total\": " << pairs.size() << ",\n";
        j << "  \"contact_pairs_active\": " << active_count << ",\n";
        j << "  \"contact_max_opening_mm\": " << max_open * 1e3 << ",\n";
        j << "  \"contact_max_penetration_mm\": " << max_pen * 1e3 << ",\n";
        j << "  \"cg_iterations\": " << res.cg_iterations << ",\n";
        j << "  \"cg_converged\": " << (res.cg_converged ? "true" : "false") << ",\n";
        j << "  \"solve_time_ms\": " << res.solve_time_ms << ",\n";
        j << "  \"max_displacement_m\": " << max_disp << ",\n";
        j << "  \"max_von_mises_pa\": " << max_vm << ",\n";
        j << "  \"fz_applied_n\": " << fz_applied << ",\n";
        j << "  \"fz_reaction_n\": " << fz_reaction << ",\n";
        j << "  \"reaction_equilibrium_error_pct\": " << eq_err_pct << "\n";
        j << "}\n";
    }
    std::cout << "Reaction equilibrium: Fz_applied=" << fz_applied
              << " N, Fz_reaction=" << fz_reaction << " N, err=" << eq_err_pct << "%\n";
    std::cout << "Done: max_disp=" << max_disp << " m, max_vm=" << max_vm / 1e6
              << " MPa, cg_iters=" << res.cg_iterations
              << " conv=" << res.cg_converged << " solve_ms=" << res.solve_time_ms << "\n";
    return 0;
}
