from main import main
from models.algo_input import AlgoInput
from models.algo_input_mode import AlgoInputMode
from algorithms.hamiltonian_path import AlgoType
import multiprocessing as mp


obstacles = [
    {"id": 1, "x": 1, "y": 10, "d": 0},
    {"id": 2, "x": 9, "y": 8, "d": 3},
    {"id": 3, "x": 6, "y": 1, "d": 1},
    {"id": 4, "x": 1, "y": 18, "d": 1},
    {"id": 5, "x": 18, "y": 18, "d": 2},
    {"id": 6, "x": 18, "y": 0, "d": 0},
    {"id": 7, "x": 12, "y": 17, "d": 2},
]
if __name__ == "__main__":
    mp.freeze_support()

    simulator_algo_input: AlgoInput = {
        "cat": "obstacles",
        "value": {
            "obstacles":  [
			{
				"d": 0,
				"id": 1,
				"x": 2,
				"y": 20
			},
			{
				"d": 3,
				"id": 2,
				"x": 18,
				"y": 16
			},
			{
				"d": 1,
				"id": 3,
				"x": 12,
				"y": 2
			},
			{
				"d": 1,
				"id": 4,
				"x": 2,
				"y": 36
			},
			{
				"d": 2,
				"id": 5,
				"x": 36,
				"y": 36
			},
			{
				"d": 0,
				"id": 6,
				"x": 36,
				"y": 0
			},
			{
				"d": 2,
				"id": 7,
				"x": 24,
				"y": 34
			}
		]
            # [
            #     {"id": 1, "x": 1, "y": 17, "d": 1},
            #     {"id": 2, "x": 4, "y": 12, "d": 2},
            #     {"id": 3, "x": 8, "y": 5, "d": 0},
            #     {"id": 4, "x": 15, "y": 2, "d": 3},
            #     {"id": 5, "x": 19, "y": 9, "d": 3},
            #     {"id": 6, "x": 11, "y": 14, "d": 1},
            #     {"id": 7, "x": 16, "y": 19, "d": 2},
            # ]
            ,
            "mode": 0 #Task 1
        },
        "server_mode": AlgoInputMode.SIMULATOR,
        "algo_type": AlgoType.EXHAUSTIVE_ASTAR
    }

    result = main(simulator_algo_input)
# print(result)