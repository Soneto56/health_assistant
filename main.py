"""智能健康管理助手 - 入口文件"""

import sys
import io
from src.agent import HealthAssistantAgent
from src.config import get_config

# 设置标准输出编码为 UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def main():
    """主函数 - 提供交互式界面"""
    print("🎯 " + "=" * 60)
    print("🎯           智能健康管理助手 (RAG+记忆增强版)")
    print("🎯 " + "=" * 60)

    config = get_config()

    # 启动时检查 API 密钥
    if not config.llm.api_key:
        print("\n⚠️  未检测到 API Key！")
        print("请按以下步骤配置：")
        print("1. 前往 https://platform.deepseek.com 获取 API Key")
        print("2. 打开项目根目录下的 .env 文件")
        print("3. 设置 HEALTH_ASSISTANT_API_KEY=你的API密钥")
        print("4. 重新运行程序")
        return

    assistant = HealthAssistantAgent(config=config)

    print(f"\n📱 记忆系统状态:")
    print(f"   短期记忆: {len(assistant.short_term_memory.memories)} 条记录")
    print(f"   长期记忆: {len(assistant.long_term_memory.memories)} 条记录")
    print("=" * 60)

    print("\n💬 进入交互模式，输入'退出'结束程序，输入'记忆状态'查看记忆")
    while True:
        try:
            user_input = input("\n💭 请输入您的健康问题: ").strip()

            if user_input.lower() in ('退出', 'exit', 'quit'):
                print("👋 感谢使用，再见！")
                break

            if user_input == "记忆状态":
                print("\n📱 记忆系统状态:")
                print(f"上下文记忆: {assistant.context_memory.get_summary()}")
                print(f"短期记忆: {assistant.short_term_memory.get_summary()}")
                print(f"长期记忆: {assistant.long_term_memory.get_summary()}")
                continue

            if user_input:
                result = assistant.run(user_input)
                print(f"\n🤖 助手回答:\n{result}")

        except KeyboardInterrupt:
            print("\n\n👋 程序被用户中断，感谢使用！")
            break
        except Exception as e:
            print(f"\n❌ 处理出错: {e}")


if __name__ == "__main__":
    main()