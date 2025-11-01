import discord
from discord import app_commands
import requests, datetime, os

# ⚙️ 환경 변수에서 불러오기
TOKEN = os.getenv("DISCORD_TOKEN")
TARGET_GUILD_ID = int(os.getenv("TARGET_GUILD_ID"))

intents = discord.Intents.default()
bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

# 🏁 F1 일정 가져오기 함수
def get_next_race():
    try:
        url = "https://ergast.com/api/f1/current.json"
        res = requests.get(url).json()
        races = res["MRData"]["RaceTable"]["Races"]
        now = datetime.datetime.utcnow()

        for race in races:
            race_time = datetime.datetime.strptime(
                race["date"] + " " + race["time"], "%Y-%m-%d %H:%M:%SZ"
            )
            if race_time > now:
                name = race["raceName"]
                circuit = race["Circuit"]["circuitName"]
                date_str = race_time.strftime("%Y-%m-%d %H:%M UTC")
                round_num = race["round"]
                return (
                    f"🏎️ **Round {round_num}: {name}**\n"
                    f"📍 {circuit}\n"
                    f"📅 {date_str}"
                )
        return "🏁 올 시즌의 모든 F1 경기가 종료되었습니다."
    except Exception as e:
        return f"⚠️ 오류 발생: {e}"

# 🧭 슬래시 명령어
@tree.command(
    name="f1", description="다음 F1 일정을 확인합니다.",
    guild=discord.Object(id=TARGET_GUILD_ID)
)
async def f1(interaction: discord.Interaction):
    await interaction.response.defer()
    info = get_next_race()
    await interaction.followup.send(info)

# 🚀 봇 준비 이벤트
@bot.event
async def on_ready():
    await tree.sync(guild=discord.Object(id=TARGET_GUILD_ID))
    print(f"✅ 봇 로그인: {bot.user} (서버 ID: {TARGET_GUILD_ID})")

bot.run(TOKEN)
