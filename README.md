# Sky Slingers

一个原创卡通弹弓物理桌面小游戏，使用 `pygame` 渲染、`pymunk` 做 2D 物理模拟，并用 `uv` 管理依赖。

## 运行

```powershell
uv run python main.py
```

## 测试

```powershell
uv run python -m unittest
```

## 操作

- 鼠标拖拽弹弓上的小鸟蓄力，松开发射。
- 飞行中点击鼠标左键或按 `Space` 触发当前小鸟技能。
- `R` 重开当前关卡。
- 胜利后按 `N` 进入下一关。
- `Esc` 退出游戏。

