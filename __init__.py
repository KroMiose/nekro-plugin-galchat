from typing import List

from pydantic import Field

from nekro_agent.api import message
from nekro_agent.api.schemas import AgentCtx
from nekro_agent.services.plugin.base import ConfigBase, NekroPlugin, SandboxMethodType

plugin = NekroPlugin(
    name="Gal 聊天选项",
    module_name="galchat",
    description="提供 Galgame 风格的聊天选项功能",
    version="0.1.0",
    author="KroMiose",
    url="https://github.com/KroMiose/nekro-agent",
)


@plugin.mount_config()
class PluginConfig(ConfigBase):
    """基础配置"""

    OPTION_MSG_PREFIX: str = Field(
        default="【Gal-Chat】",
        title="选项消息前缀",
        description="选项消息前缀",
    )
    OPTION_CHOICE_COUNT: int = Field(
        default=3,
        title="推荐选项选择数量",
        description="推荐选项选择数量",
    )


# 获取配置
config: PluginConfig = plugin.get_config(PluginConfig)


@plugin.mount_prompt_inject_method(name="galchat_prompt_inject")
async def galchat_prompt_inject(_ctx: AgentCtx):
    """Galgame Chat Options Prompt Injection"""
    return f"""Gal-Chat Mode: ON!\nYou are role-playing as a character in a Gal.\n**IMPORTANT RULES**:\n- At the end of every response, you MUST call the `push_galchat_option` tool to suggest user replies, **unless** your current response involves calling an Agent-type Sandbox Method.\n- If you call an Agent method, do NOT provide options in that response. Provide the options in your next response, after you have received and processed the result from the Agent method.\n- This is REQUIRED for every reply, not optional.\n\nWhen providing options via `push_galchat_option`:\n- Use the tool to suggest exactly {config.OPTION_CHOICE_COUNT} distinct replies that the user could send next.\n- These options should be phrased strictly from the user's perspective.\n- The options must represent plausible user responses or actions directed to the character, not the character's own actions or words.\n- Ensure the following:\n  1. The number of options must strictly match the `OPTION_CHOICE_COUNT` setting (currently {config.OPTION_CHOICE_COUNT}).\n  2. Each option should represent a plausible user response that guides the conversation towards a unique direction.\n  3. Options must be significantly different in content and tone; avoid repetitive or similar choices.\n  4. Generate the options in the same language the user is currently communicating in.\n""".strip()


@plugin.mount_sandbox_method(
    SandboxMethodType.TOOL,
    name="推送 Gal 聊天选项",
    description="推送 Gal 聊天选项",
)
async def push_galchat_option(_ctx: AgentCtx, options: List[str]):
    """Push Galgame Chat Options

    Attention: Do not expose any unnecessary technical id or key in the message content.

    Args:
        options (List[str]): 选项列表
    """
    option_text = "\n".join([f"> {option}" for _, option in enumerate(options)])
    await message.send_text(
        _ctx.from_chat_key,
        f"{config.OPTION_MSG_PREFIX}\n{option_text}".strip(),
        _ctx,
        record=False,
    )


@plugin.mount_cleanup_method()
async def clean_up():
    """清理插件"""