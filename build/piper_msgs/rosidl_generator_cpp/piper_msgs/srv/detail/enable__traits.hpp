// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from piper_msgs:srv/Enable.idl
// generated code does not contain a copyright notice

#ifndef PIPER_MSGS__SRV__DETAIL__ENABLE__TRAITS_HPP_
#define PIPER_MSGS__SRV__DETAIL__ENABLE__TRAITS_HPP_

#include "piper_msgs/srv/detail/enable__struct.hpp"
#include <rosidl_runtime_cpp/traits.hpp>
#include <stdint.h>
#include <type_traits>

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<piper_msgs::srv::Enable_Request>()
{
  return "piper_msgs::srv::Enable_Request";
}

template<>
inline const char * name<piper_msgs::srv::Enable_Request>()
{
  return "piper_msgs/srv/Enable_Request";
}

template<>
struct has_fixed_size<piper_msgs::srv::Enable_Request>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<piper_msgs::srv::Enable_Request>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<piper_msgs::srv::Enable_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<piper_msgs::srv::Enable_Response>()
{
  return "piper_msgs::srv::Enable_Response";
}

template<>
inline const char * name<piper_msgs::srv::Enable_Response>()
{
  return "piper_msgs/srv/Enable_Response";
}

template<>
struct has_fixed_size<piper_msgs::srv::Enable_Response>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<piper_msgs::srv::Enable_Response>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<piper_msgs::srv::Enable_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<piper_msgs::srv::Enable>()
{
  return "piper_msgs::srv::Enable";
}

template<>
inline const char * name<piper_msgs::srv::Enable>()
{
  return "piper_msgs/srv/Enable";
}

template<>
struct has_fixed_size<piper_msgs::srv::Enable>
  : std::integral_constant<
    bool,
    has_fixed_size<piper_msgs::srv::Enable_Request>::value &&
    has_fixed_size<piper_msgs::srv::Enable_Response>::value
  >
{
};

template<>
struct has_bounded_size<piper_msgs::srv::Enable>
  : std::integral_constant<
    bool,
    has_bounded_size<piper_msgs::srv::Enable_Request>::value &&
    has_bounded_size<piper_msgs::srv::Enable_Response>::value
  >
{
};

template<>
struct is_service<piper_msgs::srv::Enable>
  : std::true_type
{
};

template<>
struct is_service_request<piper_msgs::srv::Enable_Request>
  : std::true_type
{
};

template<>
struct is_service_response<piper_msgs::srv::Enable_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

#endif  // PIPER_MSGS__SRV__DETAIL__ENABLE__TRAITS_HPP_
