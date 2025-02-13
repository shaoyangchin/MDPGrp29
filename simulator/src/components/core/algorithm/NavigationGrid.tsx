import React from "react";
import { Position } from "../../../schemas/robot";
import { Obstacle } from "../../../schemas/obstacle";
import { addHTMLGridLables, createHTMLGrid } from "./utils/html_grid_creation";
import { AlgoTestDataInterface } from "../../../tests/algorithm";

interface NavigationGridProps {
  robotPosition: Position;
  robotPositions: Position[];
  obstacles: Obstacle[];
  canAddObstacle: boolean;
  setSelectedTest: React.Dispatch<React.SetStateAction<AlgoTestDataInterface>>;
  showPath: boolean;
}

export const NavigationGrid = (props: NavigationGridProps) => {
  const { robotPosition, robotPositions, obstacles, canAddObstacle, setSelectedTest, showPath } = props;

  const handleAddObstacle = (x: number, y: number, d: number) => {
    setSelectedTest((prev) => {
      const updated = {
        obstacles: [
          ...prev.obstacles,
          {
            id: prev.obstacles.length,
            x: x,
            y: y,
            d: d,
          },
        ],
      };
      return updated;
    });
  };

  const handleChangeObstacleDirection = (
    x: number,
    y: number,
    new_d: number
  ) => {
    setSelectedTest((prev) => {
      const updatedObstacles = prev.obstacles.map((obstacle) => {
        if (obstacle.x === x && obstacle.y === y) {
          return { ...obstacle, d: new_d };
        }
        return obstacle;
      });
      return { ...prev, obstacles: updatedObstacles };
    });
  };

  const grid = createHTMLGrid(
    robotPosition,
    robotPositions,
    obstacles,
    canAddObstacle,
    handleAddObstacle,
    handleChangeObstacleDirection,
    showPath
  );

  addHTMLGridLables(grid);

  return (
    <div className="grid-container">
      <table className="grid-table">
        <tbody>
          {grid.map((row, rowIndex) => (
            <tr key={rowIndex}>{row}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
