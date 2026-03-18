// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from piper_msgs:msg/PiperStatusMsg.idl
// generated code does not contain a copyright notice

#ifndef PIPER_MSGS__MSG__DETAIL__PIPER_STATUS_MSG__TRAITS_HPP_
#define PIPER_MSGS__MSG__DETAIL__PIPER_STATUS_MSG__TRAITS_HPP_

#include "piper_msgs/msg/detail/piper_status_msg__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<piper_msgs::msg::PiperStatusMsg>()
{
  return "piper_msgs::msg::PiperStatusMsg";
}

template<>
inline const char * name<piper_msgs::msg::PiperStatusMsg>()
{
  return "piper_msgs/msg/PiperStatusMsg";
}

template<>
struct has_fixed_size<piper_msgs::msg::PiperStatusMsg>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<piper_msgs::msg::PiperStatusMsg>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<piper_msgs::msg::PiperStatusMsg>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // PIPER_MSGS__MSG__DETAIL__PIPER_STATUS_MSG__TRAITS_HPP_
