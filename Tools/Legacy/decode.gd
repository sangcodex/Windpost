extends SceneTree

const SIDE := 161
const TARGET := 225
const SCALE := 1.16

func plain(value):
	match typeof(value):
		TYPE_VECTOR2:
			return [value.x, value.y]
		TYPE_VECTOR3:
			return [value.x, value.y, value.z]
		TYPE_PACKED_VECTOR2_ARRAY, TYPE_ARRAY:
			var list := []
			for item in value:
				list.append(plain(item))
			return list
		TYPE_DICTIONARY:
			var result := {}
			for key in value:
				result[key] = plain(value[key])
			return result
		_:
			return value

func terrain(seed_id:int, layout:int) -> Array:
	# Preserve the v1 noise field before roads, house pads or sculpting.
	var noise := FastNoiseLite.new()
	noise.seed = seed_id
	noise.frequency = .071
	noise.fractal_octaves = 3
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	var base := PackedFloat32Array()
	for row in SIDE:
		var z := row * .4 - 32.
		for col in SIDE:
			var x := col * .4 - 32.
			var n := noise.get_noise_2d(x,z)
			var a := atan2(z,x)
			var shore := 23.5 + 1.75*sin(a*3.+.6) + 1.1*sin(a*7.-1.) + 2.5*n - Vector2(x*.95,z*1.12).length()
			var hill := 3.*exp(-((x+9)*(x+9)+(z+14)*(z+14))/56.) + 1.8*exp(-((x-15)*(x-15)+(z+9)*(z+9))/52.)
			if layout==1:
				hill += maxf(0.,absf(x)-10.)*.34
				shore += 1.25+sin(z*.38)*2.5
			elif layout==2:
				shore = maxf(shore-4.8,maxf(8.5-Vector2(x-17,z+12).length(),7.-Vector2(x+18,z-10).length())+n)
				hill *= 1.5
			var level := 1.17+.33*n+.12*sin(x*.34)*cos(z*.4)+hill
			base.append(lerpf(-2.7,level,smoothstep(-4.,3.3,shore)))
	var rock := []
	for row in TARGET:
		var v := ((row*.375-42.)/SCALE+32.)/.4
		for col in TARGET:
			var u := ((42.-col*.375)/SCALE+32.)/.4
			if u<0 or v<0 or u>=SIDE-1 or v>=SIDE-1:
				rock.append(-2.7)
				continue
			var i := int(v)*SIDE+int(u)
			var low := lerpf(base[i],base[i+1],u-int(u))
			var high := lerpf(base[i+SIDE],base[i+SIDE+1],u-int(u))
			rock.append(snappedf(lerpf(low,high,v-int(v)),.0001))
	return rock

func _initialize():
	var src := FileAccess.open("res://source.bin", FileAccess.READ)
	if not src or src.get_length()<16 or src.get_32()!=src.get_length()-4:
		quit(2)
		return
	src.seek(0)
	var record = src.get_var(false)
	src.close()
	if not record is Dictionary or record.get("version")!=1 or not record.get("content") is Dictionary:
		quit(2)
		return
	var data:Dictionary = record.content
	if not data.has_all(["seed","shape","map","day","hour","season","next_id"]) or not data.map is Dictionary:
		quit(2)
		return
	var result:Dictionary = plain(record)
	result.rock = terrain(int(data.seed),int(data.shape))
	var output := FileAccess.open("res://decoded.json", FileAccess.WRITE)
	output.store_string(JSON.stringify(result))
	output.close()
	quit()
