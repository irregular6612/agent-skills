"""Local (agent-skills) additions: per-agent provider:model and the subscription CLIs."""
from paperbanana.core.config import Settings
from paperbanana.providers.registry import ProviderRegistry


def make(**kw):
    return Settings(_env_file=None, **kw)


def test_gemini_tiers_only_for_gemini():
    s = make(vlm_provider="gemini", vlm_model="gemini-2.5-flash")
    assert s.resolved_vlm_target("planner") == ("gemini", "gemini-3.6-flash")
    assert s.resolved_vlm_target("optimizer") == ("gemini", "gemini-2.5-flash-lite")
    c = make(vlm_provider="claude_code", vlm_model="sonnet")
    assert c.resolved_vlm_target("planner") == ("claude_code", "sonnet")  # no gemini name leaks


def test_provider_prefix_and_plain_override():
    s = make(vlm_provider="gemini", vlm_model="gemini-2.5-flash",
             vlm_model_critic="codex:gpt-5.5", vlm_model_planner="claude_code:opus",
             vlm_model_stylist="gemini-x")
    assert s.resolved_vlm_target("critic") == ("codex", "gpt-5.5")
    assert s.resolved_vlm_target("planner") == ("claude_code", "opus")
    assert s.resolved_vlm_target("stylist") == ("gemini", "gemini-x")
    o = make(vlm_provider="ollama", vlm_model="x", vlm_model_planner="llama3:8b")
    assert o.resolved_vlm_target("planner") == ("ollama", "llama3:8b")  # not a provider prefix


def test_pool_mixes_providers_and_shares_instances(monkeypatch):
    made = []

    def fake(settings):
        made.append((settings.vlm_provider, settings.vlm_model))
        return object()

    monkeypatch.setattr(ProviderRegistry, "create_vlm", staticmethod(fake))
    s = make(vlm_provider="codex", vlm_model="default", vlm_model_planner="claude_code:opus")
    pool = ProviderRegistry.build_vlm_pool(s)
    assert pool["planner"] is not pool["critic"]
    assert pool["critic"] is pool["stylist"]
    assert sorted(set(made)) == [("claude_code", "opus"), ("codex", "default")]


def test_codex_providers_are_registered(monkeypatch):
    import shutil
    monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/" + name)
    vlm = ProviderRegistry.create_vlm(make(vlm_provider="codex", vlm_model="default"))
    assert vlm.name == "codex"
    img = ProviderRegistry.create_image_gen(make(image_provider="codex_imagen"))
    assert img.name == "codex_imagen"
