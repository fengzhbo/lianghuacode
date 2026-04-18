# 贡献指南

欢迎为 Lianghua Code 项目做出贡献！本指南将帮助你了解如何参与项目开发。

---

## 🌟 贡献方式

### 1. 报告问题
- 使用 GitHub Issues 报告 bug
- 提供详细的复现步骤
- 附上相关日志和截图

### 2. 提出建议
- 新功能建议
- 性能优化方案
- 文档改进意见

### 3. 提交代码
- 修复 bug
- 实现新功能
- 改进测试覆盖
- 优化文档

---

## 🛠️ 开发环境设置

### 1. Fork 和克隆
```bash
# Fork 项目后克隆到本地
git clone https://github.com/YOUR_USERNAME/lianghuacode.git
cd lianghuacode
```

### 2. 设置开发环境
```bash
# 创建虚拟环境
uv venv
source .venv/bin/activate

# 安装依赖（包括开发依赖）
uv pip install -e ".[dev]"

# 运行初始化脚本
python scripts/init_project.py
```

### 3. 验证安装
```bash
# 运行测试
pytest tests/ -v

# 运行主程序
uv run python src/main.py
```

---

## 📝 代码规范

### Python 风格指南
- 遵循 [PEP 8](https://peps.python.org/pep-0008/) 规范
- 使用 [Black](https://black.readthedocs.io/) 格式化代码
- 行长度限制：88 字符

### 类型注解
所有函数都应该有类型注解：

```python
def calculate_returns(prices: pd.DataFrame) -> pd.Series:
    """计算收益率"""
    return prices.pct_change()
```

### 文档字符串
使用 Google 风格的 docstring：

```python
def fetch_data(symbol: str, period: str = "1y") -> pd.DataFrame:
    """
    获取股票数据
    
    Args:
        symbol: 股票代码
        period: 时间周期
    
    Returns:
        包含 OHLCV 数据的 DataFrame
    
    Raises:
        ValueError: 如果股票代码无效
    """
    pass
```

### 命名规范
- **变量和函数**: `snake_case`
- **类名**: `PascalCase`
- **常量**: `UPPER_CASE`
- **私有成员**: `_leading_underscore`

---

## 🔄 工作流程

### 1. 创建分支
```bash
# 更新主分支
git checkout main
git pull origin main

# 创建功能分支
git checkout -b feature/your-feature-name
# 或
git checkout -b fix/issue-description
```

### 2. 开发
```bash
# 编写代码和测试
# ...

# 格式化代码
black src/ tests/

# 运行 linting
flake8 src/ tests/

# 运行类型检查
mypy src/

# 运行测试
pytest tests/ -v --cov=src
```

### 3. 提交
```bash
# 添加更改
git add .

# 提交（遵循约定式提交规范）
git commit -m "feat: add moving average strategy"
# 或
git commit -m "fix: handle empty data in fetcher"
# 或
git commit -m "docs: update README with examples"
```

**提交类型**:
- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 重构
- `test`: 添加或修改测试
- `chore`: 构建过程或辅助工具变动

### 4. 推送和 PR
```bash
# 推送到你的 fork
git push origin feature/your-feature-name

# 然后在 GitHub 上创建 Pull Request
```

---

## ✅ Pull Request 要求

### 必须满足
- [ ] 代码通过所有测试
- [ ] 测试覆盖率 >80%
- [ ] 遵循代码规范（black, flake8, mypy）
- [ ] 更新了相关文档
- [ ] PR 描述清晰说明改动内容

### 建议包含
- [ ] 添加了新的测试用例
- [ ] 更新了 CHANGELOG
- [ ] 提供了使用示例
- [ ] 更新了 API 文档

---

## 🧪 测试要求

### 单元测试
每个新功能都应该有对应的单元测试：

```python
def test_fetch_stock_data(self):
    """测试获取股票数据"""
    fetcher = DataFetcher()
    df = fetcher.fetch_stock_data("AAPL", period="1mo")
    
    assert df is not None
    assert len(df) > 0
    assert "Close" in df.columns
```

### 运行测试
```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试文件
pytest tests/test_data.py -v

# 生成覆盖率报告
pytest tests/ --cov=src --cov-report=html

# 查看覆盖率报告
open htmlcov/index.html
```

---

## 📚 文档贡献

### 改进现有文档
- 修正拼写和语法错误
- 补充不清晰的说明
- 添加更多示例

### 创建新文档
- API 参考
- 教程和指南
- 常见问题解答

### 文档风格
- 使用清晰的标题层级
- 提供代码示例
- 包含截图或图表（如需要）
- 保持简洁明了

---

## 🎯 优先贡献领域

我们特别欢迎以下方面的贡献：

### 高优先级
1. **回测引擎** - 实现完整的回测功能
2. **性能指标** - 添加更多量化指标
3. **测试覆盖** - 提高单元测试覆盖率
4. **文档完善** - 补充 API 文档和教程

### 中优先级
5. **更多策略** - 实现经典交易策略
6. **数据处理** - 添加技术指标计算
7. **可视化** - 改进图表功能
8. **配置管理** - 增强配置灵活性

### 低优先级
9. **多数据源** - 支持更多数据提供商
10. **实盘接口** - 集成经纪商 API
11. **性能优化** - 提升执行效率
12. **风险管理** - 添加风控模块

---

## 💬 沟通渠道

- **GitHub Issues**: 报告问题和讨论功能
- **GitHub Discussions**: 一般讨论和问答
- **Pull Requests**: 代码审查和反馈

---

## 🎓 学习资源

### 量化交易
- [QuantConnect Learn](https://www.quantconnect.com/learn/)
- [Algorithmic Trading on Wikipedia](https://en.wikipedia.org/wiki/Algorithmic_trading)

### Python 最佳实践
- [Real Python](https://realpython.com/)
- [Python Best Practices](https://docs.python-guide.org/)

### 开源贡献
- [First Contributions](https://firstcontributions.github.io/)
- [How to Contribute to Open Source](https://opensource.guide/how-to-contribute/)

---

## 🏆 贡献者权益

- 在 README 的贡献者列表中列出
- 获得项目社区的认可
- 参与项目决策讨论
- 建立开源作品集

---

## ❓ 常见问题

### Q: 我是新手，能贡献吗？
A: 当然可以！从简单的文档改进或小 bug 修复开始。查看 "good first issue" 标签的问题。

### Q: 如何找到合适的任务？
A: 查看 Issues 中的 "help wanted" 和 "good first issue" 标签。

### Q: PR 多久会被审查？
A: 通常在 1-3 个工作日内会有反馈。

### Q: 我的 PR 被拒绝了怎么办？
A: 不要气馁！阅读反馈意见，改进后重新提交，或者尝试其他任务。

---

## 📜 行为准则

### 我们的承诺
- 尊重所有贡献者
- 建设性地讨论
- 接受合理的批评
- 帮助他人成长

### 不可接受的行为
- 人身攻击或侮辱
- 歧视性言论
- 骚扰行为
- 恶意破坏

---

## 🙏 致谢

感谢所有为 Lianghua Code 做出贡献的开发者！

你们的每一份贡献都让这个项目变得更好！💖

---

**准备好了吗？开始贡献吧！** 🚀
