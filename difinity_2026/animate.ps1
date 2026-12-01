param([string]$Deck = (Join-Path $PSScriptRoot "python-notebooks-in-fabric.pptx"))
# Adds the click animations build-deck.py marked: a shape named a<k>_... fades in on click k of its slide,
# together with the other shapes of the same k. Every slide fades in.
$FADE = 10            # msoAnimEffectFade
$ON_CLICK = 1         # msoAnimTriggerOnPageClick
$WITH_PREVIOUS = 2    # msoAnimTriggerWithPrevious
$app = New-Object -ComObject PowerPoint.Application
try {
  $pres = $app.Presentations.Open((Resolve-Path $Deck).Path, $false, $false, $false)
  $total = 0
  foreach ($s in $pres.Slides) {
    $s.SlideShowTransition.EntryEffect = 3849   # ppEffectFadeSmoothly
    $s.SlideShowTransition.Duration = 0.4
    $marked = @()
    $z = 0
    foreach ($sh in $s.Shapes) {
      $z++
      if ($sh.Name -match '^a(\d+)_') { $marked += [pscustomobject]@{ Shape = $sh; Step = [int]$Matches[1]; Z = $z } }
    }
    $prev = -1
    foreach ($m in ($marked | Sort-Object Step, Z)) {
      $trigger = if ($m.Step -ne $prev) { $ON_CLICK } else { $WITH_PREVIOUS }
      $e = $s.TimeLine.MainSequence.AddEffect($m.Shape, $FADE, 0, $trigger)
      $e.Timing.Duration = 0.5
      $prev = $m.Step
      $total++
    }
  }
  $pres.Save(); $pres.Close()
  "animated $total shapes"
} finally { $app.Quit(); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null }
