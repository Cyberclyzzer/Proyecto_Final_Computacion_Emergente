"""
Script de prueba para verificar las optimizaciones del solver de Sudoku
"""

from sudoku_genetic_solver import SudokuSolver, create_sample_sudoku, validate_solution

def run_tests(num_tests=5):
    print('=' * 60)
    print('PRUEBAS DE OPTIMIZACIÓN DEL SUDOKU GENÉTICO')
    print('=' * 60)
    
    results = []
    
    for i in range(num_tests):
        problem = create_sample_sudoku()
        solver = SudokuSolver(
            problem, 
            population_size=500, 
            mutation_rate=0.15
        )
        solution = solver.solve(
            max_generations=2000, 
            stagnation_limit=30, 
            verbose=False,
            restart_on_stagnation=True
        )
        
        is_valid, errors = validate_solution(solution.grid)
        blocks_ok = solution.verify_block_integrity()
        
        results.append({
            'generation': solver.generation,
            'fitness': solution.fitness,
            'blocks_ok': blocks_ok,
            'valid': is_valid
        })
        
        status = 'SI' if is_valid else 'NO'
        print(f'Prueba {i+1}: Gen={solver.generation:4d}, Fitness={solution.fitness}, '
              f'Bloques OK={blocks_ok}, Valido={status}')
    
    # Resumen
    print('=' * 60)
    print('RESUMEN:')
    valid_count = sum(1 for r in results if r['valid'])
    blocks_ok_count = sum(1 for r in results if r['blocks_ok'])
    avg_fitness = sum(r['fitness'] for r in results) / len(results)
    avg_gen = sum(r['generation'] for r in results) / len(results)
    
    print(f'  Soluciones válidas: {valid_count}/{num_tests}')
    print(f'  Bloques correctos:  {blocks_ok_count}/{num_tests} (CRÍTICO - debe ser 100%)')
    print(f'  Fitness promedio:   {avg_fitness:.2f}')
    print(f'  Generaciones prom:  {avg_gen:.0f}')
    print('=' * 60)

if __name__ == '__main__':
    run_tests(5)
