from typing import NotRequired, TypedDict


class WireChannel(TypedDict):
    id: str
    type: int
    guild_id: NotRequired[str]
    name: NotRequired[str]
    topic: NotRequired[str]
    position: NotRequired[int]
    parent_id: NotRequired[str]


class WireEmbed(TypedDict):
    title: NotRequired[str]
    description: NotRequired[str]
    url: NotRequired[str]
    timestamp: NotRequired[str]
    color: NotRequired[int]


class WireMessage(TypedDict):
    id: str
    channel_id: str
    author: WireUser
    content: str
    embeds: list[WireEmbed]
    attachments: list[WireAttachment]


class WireAttachment(TypedDict):
    id: str
    filename: str
    title: str | None
    description: str | None
    size: int
    url: str | None
    expires: str | None


class WireUser(TypedDict):
    id: str
    username: str
    discriminator: str
    global_name: str | None
    bot: NotRequired[bool]
    system: NotRequired[bool]
    flags: int


class WireUserProfile(TypedDict):
    bio: str | None
    pronouns: str | None
    accent_color: int | None


class WireUserProfileFull(TypedDict):
    user_profile: WireUserProfile


class WireGuild(TypedDict):
    id: str
    name: str
    icon: str | None
    owner_id: str
    roles: list[WireRole]
    channels: list[WireChannel]


class WireRole(TypedDict):
    id: str
    name: str
    color: int
    position: int
    hoist_position: int
    permissions: str


class WireMember(TypedDict):
    user: WireUser
    nick: str | None
    avatar: str | None
    banner: str | None
    accent_color: int | None
    roles: list[str]
    joined_at: str
