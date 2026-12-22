run lambda { |env|
  got = 0
  if env['rack.input'] then while (d = env['rack.input'].read(1 << 20)) do break if d.empty?; got += d.bytesize end end
  h = env.select { |k, _| k.start_with?('HTTP_') }.transform_keys { |k| k[5..].downcase.tr('_', '-') }
  url = env['REQUEST_URI'] || env['PATH_INFO']
  out = %({"url": #{url.length}, "x": #{h['x-test'].to_s.length}, "pad": #{h.sum { |k, v| k.start_with?('x-pad') ? v.length : 0 }}, "n": #{h.count { |k, _| k.start_with?('x-n') }}, "body": #{got}})
  [200, { 'content-type' => 'application/json', 'content-length' => out.length.to_s }, [out]]
}
