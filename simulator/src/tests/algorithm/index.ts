import { Obstacle } from "../../schemas/obstacle";
import { AlgoTestBasicMock } from "./basic_mock";
import { AlgoTestBasicUTurn } from "./basic_u_turn";
import { AlgoTestCorners } from "./corners";
import { AlgoTestCustom } from "./custom";
import { AlgoTestObstacles_5_Basic } from "./obstacles_5";
import { AlgoTestObstacles_7 } from "./obstacles_7";
import {PYP_8_obstacles_1_250312} from "./obstacles_8";
import { AlgoTestShapes_V } from "./shapes";
import {
  AlgoTestCollisionCheck_A,
  AlgoTestCollisionCheck_B,
  AlgoTestCollisionCheck_C,
} from "./collision_check";
import {
  PYP_5_Obstacles_1_250312,
} from "./pyp_obstacles_5";
import {
  PYP_7_Obstacles_1_250312,
} from "./pyp_obstacles_7";
import {
  Obstacle_on_board_TR,
  Obstacle_on_board_BL,
  Obstacle_on_board_BR,
} from "./obstacle_on_board";
import { AlgoTestOfficialMockLayout } from "./official_mock_layout";

/** Interface for Algorithm Test Data
 * @param obstacles An array of Obstacles.
 */
export interface AlgoTestDataInterface {
  obstacles: Obstacle[];
}

export enum AlgoTestEnum {
  Custom = "Custom",
  Basic_Mock = "Basic Mock",
  Basic_U_Turn = "Basic U-Turn",
  Corners = "Corners",
  Obstacles_7 = "7 Obstacles",
  Shapes_V = "V Shape",
  Obstacles_5_Basic = "5 Obstacles (Basic)",
  AlgoTestCollisionCheck_A = "Collision Checking (A)",
  AlgoTestCollisionCheck_B = "Collision Checking (B)",
  AlgoTestCollisionCheck_C = "Collision Checking (C)",
  AlgoTestOfficialMockLayout = "Official Mock Layout",
  PYP_5_Obstacles_1_250312 = "5 Obstacle PYP 1",
  PYP_7_Obstacles_1_250312 = "7 Obstacle PYP 1",
  PYP_8_obstacles_1_250312 = "8 Obstacle PYP 1",
  Obstacle_on_board_BL = "5 Obstacle on board BL",
  Obstacle_on_board_TR = "7 Obstacle on board TR",
  Obstacle_on_board_BR = "6 Obstacle on board BR",
}

export const AlgoTestEnumsList = [
  AlgoTestEnum.Custom,
  AlgoTestEnum.Basic_Mock,
  AlgoTestEnum.Basic_U_Turn,
  AlgoTestEnum.Corners,
  AlgoTestEnum.Obstacles_7,
  AlgoTestEnum.Shapes_V,
  AlgoTestEnum.Obstacles_5_Basic,
  AlgoTestEnum.AlgoTestCollisionCheck_A,
  AlgoTestEnum.AlgoTestCollisionCheck_B,
  AlgoTestEnum.AlgoTestCollisionCheck_C,
  AlgoTestEnum.AlgoTestOfficialMockLayout,
  AlgoTestEnum.PYP_5_Obstacles_1_250312,
  AlgoTestEnum.PYP_7_Obstacles_1_250312,
  AlgoTestEnum.PYP_8_obstacles_1_250312,
  AlgoTestEnum.Obstacle_on_board_BL,
  AlgoTestEnum.Obstacle_on_board_TR,
  AlgoTestEnum.Obstacle_on_board_BR,
];

export const AlgoTestEnumMapper = {
  [AlgoTestEnum.Custom]: AlgoTestCustom,
  [AlgoTestEnum.Basic_Mock]: AlgoTestBasicMock,
  [AlgoTestEnum.Basic_U_Turn]: AlgoTestBasicUTurn,
  [AlgoTestEnum.Corners]: AlgoTestCorners,
  [AlgoTestEnum.Obstacles_7]: AlgoTestObstacles_7,
  [AlgoTestEnum.Shapes_V]: AlgoTestShapes_V,
  [AlgoTestEnum.Obstacles_5_Basic]: AlgoTestObstacles_5_Basic,
  [AlgoTestEnum.AlgoTestCollisionCheck_A]: AlgoTestCollisionCheck_A,
  [AlgoTestEnum.AlgoTestCollisionCheck_B]: AlgoTestCollisionCheck_B,
  [AlgoTestEnum.AlgoTestCollisionCheck_C]: AlgoTestCollisionCheck_C,
  [AlgoTestEnum.AlgoTestOfficialMockLayout]: AlgoTestOfficialMockLayout,
  [AlgoTestEnum.PYP_5_Obstacles_1_250312]: PYP_5_Obstacles_1_250312,
  [AlgoTestEnum.PYP_7_Obstacles_1_250312]: PYP_7_Obstacles_1_250312,
  [AlgoTestEnum.PYP_8_obstacles_1_250312]: PYP_8_obstacles_1_250312,
  [AlgoTestEnum.Obstacle_on_board_BL]: Obstacle_on_board_BL,
  [AlgoTestEnum.Obstacle_on_board_TR]: Obstacle_on_board_TR,
  [AlgoTestEnum.Obstacle_on_board_BR]: Obstacle_on_board_BR,
};

// Specific Test Exports
export { AlgoTestCustom } from "./custom";
export { AlgoTestBasicMock } from "./basic_mock";
export { AlgoTestBasicUTurn } from "./basic_u_turn";
export { AlgoTestCorners } from "./corners";
export { AlgoTestObstacles_7 } from "./obstacles_7";
export { AlgoTestShapes_V } from "./shapes";
export { AlgoTestObstacles_5_Basic } from "./obstacles_5";
export {
  AlgoTestCollisionCheck_A,
  AlgoTestCollisionCheck_B,
  AlgoTestCollisionCheck_C,
} from "./collision_check";
export { AlgoTestOfficialMockLayout } from "./official_mock_layout";
