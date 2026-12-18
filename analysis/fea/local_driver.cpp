// Local 3D T10 submodel driver for the O-ring gland R0.4 fillets.
// Solves the exact-geometry local sector with prescribed displacements mapped
// from the global assembly solution on all non-groove boundary nodes and
// pressure loading on the upper and lower gland surfaces.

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
#include <unordered_map>
#include <vector>

namespace fs = std::filesystem;

struct FaceRec {
    std::array<int, 6> nodes;
    int group;
    int body;
};

static std::vector<double> read_numbers(const std::string& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("cannot open " + path);
    std::vector<double> vals;
    double x;
    while (in >> x) vals.push_back(x);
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
    if (argc < 6) {
        std::cerr << "usage: local_fea <local_mesh_dir> <global_mesh_dir> <global_run_dir> <operating|proof> <out_dir>\n";
        return 1;
    }
    const std::string local_dir = argv[1];
    const std::string global_dir = argv[2];
    const std::string global_run = argv[3];
    const std::string load_case = argv[4];
    const std::string out_dir = argv[5];

    auto lnv = read_numbers(local_dir + "/nodes.txt");
    const int lnn = static_cast<int>(lnv.size() / 3);
    std::vector<int> lbody;
    auto ltets = read_tets(local_dir + "/tets.txt", lbody);
    const int lnt = static_cast<int>(ltets.size());
    std::vector<FaceRec> faces;
    {
        std::ifstream in(local_dir + "/faces.txt");
        FaceRec fr;
        while (in >> fr.nodes[0] >> fr.nodes[1] >> fr.nodes[2] >> fr.nodes[3] >> fr.nodes[4] >> fr.nodes[5] >> fr.group >> fr.body) {
            faces.push_back(fr);
        }
    }
    std::vector<int> dir_nodes;
    {
        std::ifstream in(local_dir + "/dirichlet_nodes.txt");
        int n;
        while (in >> n) dir_nodes.push_back(n);
    }

    // Global mesh and solution
    auto gnv = read_numbers(global_dir + "/nodes.txt");
    const int gnn = static_cast<int>(gnv.size() / 3);
    std::vector<int> gt_body;
    auto gtets = read_tets(global_dir + "/tets.txt", gt_body);
    std::vector<char> is_fp(gnn, 0);
    for (size_t e = 0; e < gtets.size(); ++e) {
        if (gt_body[e] != 3) continue;
        for (int k = 0; k < 10; ++k) is_fp[gtets[e][k]] = 1;
    }
    std::vector<int> fp_nodes;
    fp_nodes.reserve(gnn);
    for (int i = 0; i < gnn; ++i) if (is_fp[i]) fp_nodes.push_back(i);
    std::vector<double> gu(static_cast<size_t>(gnn) * 3);
    {
        std::ifstream fin(global_run + "/u.bin", std::ios::binary);
        if (!fin) throw std::runtime_error("cannot open global u.bin");
        fin.read(reinterpret_cast<char*>(gu.data()), gu.size() * sizeof(double));
    }

    set_dimension(3);
    g_dim = 3;
    Mesh m;
    m.dim = 3;
    m.mat = Material{193.0e9, 0.30, 8000.0, 0.0, 16.0e-6, 15.0, 500.0};
    m.nodes.resize(lnn);
    for (int i = 0; i < lnn; ++i) m.nodes[i] = {lnv[3 * i], lnv[3 * i + 1], lnv[3 * i + 2]};
    m.tet10_elements = ltets;
    std::cout << "Local mesh: " << lnn << " nodes, " << lnt << " T10, dofs=" << m.num_dofs()
              << ", dirichlet nodes=" << dir_nodes.size() << "\n";

    // Map local Dirichlet nodes to nearest global faceplate node
    for (int ln : dir_nodes) {
        const Node& p = m.nodes[ln];
        double best = 1e30;
        int best_g = -1;
        for (int gn : fp_nodes) {
            double dx = p.x - gnv[3 * gn];
            double dy = p.y - gnv[3 * gn + 1];
            double dz = p.z - gnv[3 * gn + 2];
            double d2 = dx * dx + dy * dy + dz * dz;
            if (d2 < best) { best = d2; best_g = gn; }
        }
        if (best_g < 0) throw std::runtime_error("no closest global node");
        for (int d = 0; d < 3; ++d) {
            m.dirichlet.push_back({ln, d, gu[3 * best_g + d]});
        }
    }

    double p_up = (load_case == "operating") ? 4.5e6 : 6.0e6;
    double p_low = (load_case == "operating") ? 3.5e6 : 0.0;
    std::vector<std::vector<std::vector<int>>> gf(3);
    for (const auto& f : faces) {
        std::vector<int> v(f.nodes.begin(), f.nodes.end());
        if (f.group >= 0 && f.group < (int)gf.size()) gf[f.group].push_back(v);
    }
    std::cout << "Local pressure: upper groove=" << p_up / 1e6 << " MPa lower=" << p_low / 1e6
              << " MPa; faces upper=" << gf[1].size() << " lower=" << gf[2].size() << "\n";
    loads_3d::apply_surface_pressure(m, gf[1], p_up, true);
    if (p_low != 0.0) loads_3d::apply_surface_pressure(m, gf[2], p_low, true);

    fea::SolverConfig cfg;
    cfg.solver = LinearSolverType::CG;
    cfg.prec = preconditioners::PreconditionerType::BLOCK_JACOBI;
    cfg.bc_mode = BCEnforcement::ELIMINATION;
    cfg.integration = IntegrationType::FULL;
    cfg.cg_max_iter = 15000;
    cfg.cg_tol = 1e-8;
    cfg.verbose = true;
    auto res = fea::solve(m, cfg);
    const auto& u = res.displacement;
    fs::create_directories(out_dir);
    {
        std::ofstream f(out_dir + "/u.bin", std::ios::binary);
        for (int i = 0; i < lnn; ++i)
            for (int d = 0; d < 3; ++d) {
                double v = u[m.dof_index(i, d)];
                f.write(reinterpret_cast<const char*>(&v), sizeof(double));
            }
    }
    {
        std::ofstream f(out_dir + "/stress.bin", std::ios::binary);
        for (int e = 0; e < lnt; ++e) {
            const auto& s = res.stresses[e];
            double vals[7] = {s.von_mises, s.sigma_xx, s.sigma_yy, s.sigma_zz,
                              s.sigma_xy, s.sigma_yz, s.sigma_xz};
            f.write(reinterpret_cast<const char*>(vals), sizeof(vals));
        }
    }
    double max_disp = 0.0, max_vm = 0.0;
    for (int i = 0; i < lnn; ++i) {
        double ux = u[m.dof_index(i, 0)], uy = u[m.dof_index(i, 1)], uz = u[m.dof_index(i, 2)];
        max_disp = std::max(max_disp, std::sqrt(ux * ux + uy * uy + uz * uz));
    }
    for (int e = 0; e < lnt; ++e) max_vm = std::max(max_vm, res.stresses[e].von_mises);
    {
        std::ofstream j(out_dir + "/solver_summary.json");
        j << std::setprecision(10);
        j << "{\n";
        j << "  \"local_dir\": \"" << local_dir << "\",\n";
        j << "  \"global_run\": \"" << global_run << "\",\n";
        j << "  \"load_case\": \"" << load_case << "\",\n";
        j << "  \"nodes\": " << lnn << ",\n";
        j << "  \"tets\": " << lnt << ",\n";
        j << "  \"dofs\": " << m.num_dofs() << ",\n";
        j << "  \"dirichlet_nodes\": " << dir_nodes.size() << ",\n";
        j << "  \"cg_iterations\": " << res.cg_iterations << ",\n";
        j << "  \"cg_converged\": " << (res.cg_converged ? "true" : "false") << ",\n";
        j << "  \"solve_time_ms\": " << res.solve_time_ms << ",\n";
        j << "  \"max_displacement_m\": " << max_disp << ",\n";
        j << "  \"max_von_mises_pa\": " << max_vm << "\n";
        j << "}\n";
    }
    std::cout << "Local done: max_vm=" << max_vm / 1e6 << " MPa cg_iters=" << res.cg_iterations
              << " conv=" << res.cg_converged << " ms=" << res.solve_time_ms << "\n";
    return 0;
}
